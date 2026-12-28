#!/usr/bin/env python3
"""BigQuery exploration/query tool for the bigquery skill.

Wraps google-cloud-bigquery with JSON output, partition-aware sampling,
dry-run cost estimates, and a confirm-before-mutate guard for destructive SQL.
Mirrors the tool surface of the retired bq-mcp-server, minus the separate process.
"""
import argparse
import datetime
import decimal
import json
import os
import re
import sys

from google.cloud import bigquery
import google.auth

IDENT_RE = re.compile(r"^[a-zA-Z0-9_\-]+$")
COLUMN_PATH_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*(\.[a-zA-Z_][a-zA-Z0-9_]*)*$")
BLOCKED_RE = re.compile(r"^\s*(DELETE|UPDATE|DROP|TRUNCATE|ALTER|MERGE|CALL|INSERT)\b", re.IGNORECASE)
REPLACE_RE = re.compile(r"^\s*CREATE\s+OR\s+REPLACE\b", re.IGNORECASE)
STRIP_COMMENTS_RE = re.compile(r"--[^\n]*|/\*.*?\*/", re.DOTALL)
DAILY_PARTITION_ID_RE = re.compile(r"^[0-9]{8}$")

DEFAULT_PRICE_PER_TIB = 6.25


def fail(msg, code=1):
    print(json.dumps({"error": msg}, indent=2))
    sys.exit(code)


def resolve_project(explicit):
    if explicit:
        return explicit
    if os.environ.get("BQ_DEFAULT_PROJECT"):
        return os.environ["BQ_DEFAULT_PROJECT"]
    try:
        _, project = google.auth.default()
        if project:
            return project
    except Exception:
        pass
    fail("no project resolved: pass --project, set BQ_DEFAULT_PROJECT, or run `gcloud auth application-default login`")


def parse_table_ref(table_arg, project_flag):
    """dataset.table or project.dataset.table -> (project, dataset, table)."""
    ref = table_arg.strip().strip("`")
    parts = ref.split(".")
    if len(parts) == 2:
        dataset, table = parts
        for seg, label in ((dataset, "dataset"), (table, "table")):
            if not IDENT_RE.match(seg):
                fail(f"invalid {label} identifier: {seg!r}")
        return resolve_project(project_flag), dataset, table
    if len(parts) == 3:
        project, dataset, table = parts
        for seg, label in ((project, "project"), (dataset, "dataset"), (table, "table")):
            if not IDENT_RE.match(seg):
                fail(f"invalid {label} identifier: {seg!r}")
        return project, dataset, table
    fail(f"--table must be dataset.table or project.dataset.table, got {table_arg!r}")


def json_default(obj):
    if isinstance(obj, datetime.datetime):
        return obj.isoformat()
    if isinstance(obj, (datetime.date, datetime.time)):
        return obj.isoformat()
    if isinstance(obj, decimal.Decimal):
        return float(obj)
    if isinstance(obj, bytes):
        return obj.hex()
    if hasattr(obj, "items"):
        return dict(obj.items())
    return str(obj)


def emit(data):
    print(json.dumps(data, indent=2, default=json_default))


# ---- destructive-statement guard ----
# Not a hard block: run_query refuses these unless --confirm-destructive is
# passed. The skill instructs the agent to only ever pass that flag after the
# user has explicitly approved this exact statement in the chat.

def destructive_reason(sql):
    """Return the keyword/phrase that makes sql destructive, or None."""
    clean = STRIP_COMMENTS_RE.sub("", sql)
    for stmt in clean.split(";"):
        stmt = stmt.strip()
        if not stmt:
            continue
        m = BLOCKED_RE.match(stmt)
        if m:
            return m.group(1).upper()
        if REPLACE_RE.match(stmt):
            return "CREATE OR REPLACE"
    return None


# ---- usage summary ----

def usage_summary(job):
    price_env = os.environ.get("BQ_ESTIMATED_QUERY_PRICE_PER_TIB_USD")
    try:
        price = float(price_env) if price_env else DEFAULT_PRICE_PER_TIB
    except ValueError:
        price = DEFAULT_PRICE_PER_TIB
    bytes_processed = getattr(job, "total_bytes_processed", None) or 0
    cache_hit = bool(getattr(job, "cache_hit", False))
    summary = {
        "job_id": getattr(job, "job_id", None),
        "cache_hit": cache_hit,
        "total_bytes_processed": bytes_processed,
        "gigabytes_processed": round(bytes_processed / 1e9, 4) if bytes_processed else 0,
    }
    slot_ms = getattr(job, "slot_millis", None)
    if slot_ms:
        summary["total_slot_ms"] = slot_ms
    started, ended = getattr(job, "started", None), getattr(job, "ended", None)
    if started and ended:
        summary["elapsed_ms"] = int((ended - started).total_seconds() * 1000)
    if price > 0:
        cost = 0.0 if cache_hit else (bytes_processed / (1024 ** 4)) * price
        summary["estimated_cost_usd"] = round(cost, 6)
        summary["estimated_cost_price_per_tib_usd"] = price
    return summary


# ---- schema / partitioning helpers ----

def field_to_dict(f):
    d = {"name": f.name, "type": f.field_type, "mode": f.mode}
    if f.description:
        d["description"] = f.description
    if f.field_type in ("RECORD", "STRUCT") and f.fields:
        d["fields"] = [field_to_dict(sf) for sf in f.fields]
    return d


def collect_json_paths(schema, prefix=""):
    out = []
    for f in schema:
        name = f"{prefix}.{f.name}" if prefix else f.name
        if f.field_type == "JSON":
            out.append(name)
        if f.field_type in ("RECORD", "STRUCT") and f.fields:
            out.extend(collect_json_paths(f.fields, name))
    return out


def field_type_of(schema, name):
    for f in schema:
        if f.name == name:
            return f.field_type
    return None


def build_partitioning_summary(t):
    tp = t.time_partitioning
    rp = t.range_partitioning
    clustering = t.clustering_fields
    require_filter = bool(getattr(t, "require_partition_filter", False))
    if not tp and not rp and not clustering:
        return None
    out = {"require_partition_filter": require_filter}
    hints = []
    if tp:
        out["time_partitioning"] = {
            "type": tp.type_,
            "field": tp.field,
            "expiration_ms": tp.expiration_ms,
        }
        if tp.field:
            hints.append(f"Time-partitioned on column '{tp.field}' ({tp.type_}). Put predicates on that column.")
        else:
            hints.append("Time-partitioned table (ingestion time). Prefer filters on _PARTITIONDATE/_PARTITIONTIME.")
        if require_filter:
            hints.append("require_partition_filter is true — queries must include a partition-compatible predicate.")
        hints.append("For exploration, restrict to recent partitions (e.g. last 7 days) unless full history is needed.")
    if rp:
        rng = rp.range_
        out["range_partitioning"] = {
            "field": rp.field,
            "start": rng.start if rng else None,
            "end": rng.end if rng else None,
            "interval": rng.interval if rng else None,
        }
        hints.append(f"Integer range-partitioned on '{rp.field}' — narrow the key range when exploring.")
    if clustering:
        out["clustering_fields"] = list(clustering)
        hints.append(f"Clustered by: {', '.join(clustering)} — equality/range filters on leading cluster columns reduce scanned data.")
    out["exploration_hint"] = " ".join(hints)
    return out


def build_time_partition_predicate(meta, lookback_days):
    tp = meta.time_partitioning
    if not tp:
        return None
    ptype = tp.type_ or "DAY"
    if tp.field:
        ft = field_type_of(meta.schema, tp.field)
        if ft == "DATE":
            return f"`{tp.field}` >= DATE_SUB(CURRENT_DATE(), INTERVAL {lookback_days} DAY)"
        if ft == "DATETIME":
            return f"`{tp.field}` >= DATETIME_SUB(CURRENT_DATETIME(), INTERVAL {lookback_days} DAY)"
        return f"`{tp.field}` >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {lookback_days} DAY)"
    if ptype == "HOUR":
        hours = max(lookback_days * 24, 24)
        return f"_PARTITIONTIME >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL {hours} HOUR)"
    if ptype == "MONTH":
        return f"_PARTITIONDATE >= DATE_SUB(DATE_TRUNC(CURRENT_DATE(), MONTH), INTERVAL {lookback_days} MONTH)"
    if ptype == "YEAR":
        return f"_PARTITIONDATE >= DATE_SUB(DATE_TRUNC(CURRENT_DATE(), YEAR), INTERVAL {lookback_days} YEAR)"
    return f"_PARTITIONDATE >= DATE_SUB(CURRENT_DATE(), INTERVAL {lookback_days} DAY)"


def fetch_latest_daily_partition_id(client, project, dataset, table):
    sql = f"""
        SELECT MAX(partition_id) AS latest_pid
        FROM `{project}.{dataset}.INFORMATION_SCHEMA.PARTITIONS`
        WHERE table_catalog = @catalog AND table_schema = @dataset AND table_name = @tbl
    """
    job_config = bigquery.QueryJobConfig(query_parameters=[
        bigquery.ScalarQueryParameter("catalog", "STRING", project),
        bigquery.ScalarQueryParameter("dataset", "STRING", dataset),
        bigquery.ScalarQueryParameter("tbl", "STRING", table),
    ])
    rows = list(client.query(sql, job_config=job_config).result())
    if not rows or rows[0]["latest_pid"] is None:
        return ""
    return str(rows[0]["latest_pid"]).strip()


def build_latest_partition_predicate(meta, partition_id):
    if not partition_id or not DAILY_PARTITION_ID_RE.match(partition_id):
        return None
    tp = meta.time_partitioning
    if not tp:
        return None
    d = f"{partition_id[0:4]}-{partition_id[4:6]}-{partition_id[6:8]}"
    if tp.field:
        ft = field_type_of(meta.schema, tp.field)
        if ft == "DATE":
            return f"`{tp.field}` = DATE('{d}')"
        if ft == "TIMESTAMP":
            return f"`{tp.field}` >= TIMESTAMP('{d}') AND `{tp.field}` < TIMESTAMP_ADD(TIMESTAMP('{d}'), INTERVAL 1 DAY)"
        return f"DATE(`{tp.field}`) = DATE('{d}')"
    return f"_PARTITIONDATE = DATE('{d}')"


def resolve_partition_predicate(client, project, dataset, table, meta, scope, lookback_days):
    tp = meta.time_partitioning
    rp = meta.range_partitioning
    effective = scope
    if scope == "auto":
        effective = "lookback" if tp else "none"
    if effective == "none":
        if scope == "none":
            return None, "partition_scope=none: skipping partition filter."
        if scope == "auto":
            return None, "No time partitioning — no partition filter."
        return None, "partition_scope requested but table has no time partitioning."
    if rp and not tp:
        return None, "integer range partitioning detected — add your own range filter; automatic partition filter skipped."

    lookback = max(lookback_days, 1)

    if effective == "latest_partition":
        pid = fetch_latest_daily_partition_id(client, project, dataset, table)
        pred = build_latest_partition_predicate(meta, pid)
        if pred:
            return pred, f"Applied latest partition_id={pid} from INFORMATION_SCHEMA.PARTITIONS."
        fallback = build_time_partition_predicate(meta, lookback)
        if fallback:
            return fallback, "latest_partition ID unavailable/unparsable; fell back to recent lookback window."
        return None, "could not build a partition predicate."

    if effective == "lookback":
        pred = build_time_partition_predicate(meta, lookback)
        if pred:
            return pred, f"Applied recent-partition window (~{lookback} day(s)) for time pruning."
        return None, None

    return None, None


# ---- subcommands ----

def cmd_list_datasets(args):
    project = resolve_project(args.project)
    client = bigquery.Client(project=project)
    out = []
    for ds in client.list_datasets():
        meta = client.get_dataset(ds.reference)
        out.append({
            "dataset_id": ds.dataset_id,
            "full_id": f"{project}.{ds.dataset_id}",
            "location": meta.location,
            "labels": meta.labels or {},
        })
    emit({"data": out, "note": "metadata only; no query bytes billed"})


def cmd_list_tables(args):
    project = resolve_project(args.project)
    if not IDENT_RE.match(args.dataset):
        fail(f"invalid dataset identifier: {args.dataset!r}")
    client = bigquery.Client(project=project)
    out = []
    for t in client.list_tables(f"{project}.{args.dataset}"):
        out.append({
            "table_id": t.table_id,
            "full_id": f"{project}.{args.dataset}.{t.table_id}",
            "table_type": t.table_type,
            "created": t.created.isoformat() if t.created else None,
        })
    emit({"data": out, "note": "metadata only; no query bytes billed"})


def cmd_dataset_info(args):
    project = resolve_project(args.project)
    if not IDENT_RE.match(args.dataset):
        fail(f"invalid dataset identifier: {args.dataset!r}")
    client = bigquery.Client(project=project)
    ds = client.get_dataset(f"{project}.{args.dataset}")
    emit({"data": {
        "dataset_id": args.dataset,
        "full_id": f"{project}.{args.dataset}",
        "description": ds.description,
        "location": ds.location,
        "created": ds.created.isoformat() if ds.created else None,
        "modified": ds.modified.isoformat() if ds.modified else None,
        "labels": ds.labels or {},
        "default_table_expiration_ms": ds.default_table_expiration_ms,
    }, "note": "metadata only; no query bytes billed"})


def cmd_schema(args):
    project, dataset, table = parse_table_ref(args.table, args.project)
    client = bigquery.Client(project=project)
    t = client.get_table(f"{project}.{dataset}.{table}")
    schema = [field_to_dict(f) for f in t.schema]
    json_paths = collect_json_paths(t.schema)
    partitioning = build_partitioning_summary(t)
    emit({"data": {
        "full_table_id": f"{project}.{dataset}.{table}",
        "table_type": t.table_type,
        "description": t.description,
        "num_rows": t.num_rows,
        "num_bytes": t.num_bytes,
        "created": t.created.isoformat() if t.created else None,
        "modified": t.modified.isoformat() if t.modified else None,
        "location": t.location,
        "schema": schema,
        "json_column_paths": json_paths or None,
        "partitioning": partitioning,
    }, "note": "metadata only; no query bytes billed"})


def cmd_preview(args):
    project, dataset, table = parse_table_ref(args.table, args.project)
    limit = min(max(args.limit, 1), 100)
    client = bigquery.Client(project=project)
    rows = client.list_rows(f"{project}.{dataset}.{table}", max_results=limit)
    out = [dict(r.items()) for r in rows]
    emit({"data": out, "note": "sequential read from storage (not a query job); no bytes billed"})


def cmd_sample(args):
    project, dataset, table = parse_table_ref(args.table, args.project)
    pct = args.pct
    if not (0 < pct <= 100):
        fail(f"--pct must be in (0, 100], got {pct}")
    limit = min(max(args.limit, 1), 500)
    lookback_days = min(max(args.lookback_days, 1), 366)
    columns = [c.strip() for c in args.columns.split(",")] if args.columns else []
    for c in columns:
        if not COLUMN_PATH_RE.match(c):
            fail(f"invalid column path: {c!r}")

    client = bigquery.Client(project=project)
    meta = client.get_table(f"{project}.{dataset}.{table}")
    predicate, note = resolve_partition_predicate(client, project, dataset, table, meta, args.partition_scope, lookback_days)

    select_list = ", ".join(columns) if columns else "*"
    full_ref = f"`{project}.{dataset}.{table}`"
    sql = f"SELECT {select_list} FROM {full_ref} TABLESAMPLE SYSTEM ({pct} PERCENT)"
    if predicate:
        sql += f" WHERE {predicate}"
    sql += f" LIMIT {limit}"

    job = client.query(sql)
    result_iter = job.result(max_results=limit)
    rows = [dict(r.items()) for r in result_iter]

    guidance = ("Rows come from TABLESAMPLE SYSTEM — an approximate random subset of storage blocks, not the first rows. "
                "When time-partitioned, a partition predicate is applied by default so exploration hits recent data only. "
                "For exhaustive stats or a full scan, use --partition-scope none, raise --pct, or use the query command.")
    if note:
        guidance = note + "\n\n" + guidance

    emit({"data": {
        "full_table_id": f"{project}.{dataset}.{table}",
        "sampling_strategy": "TABLESAMPLE_SYSTEM",
        "tablesample_percent": pct,
        "sql": sql,
        "columns_requested": columns or None,
        "partition_predicate": predicate,
        "partition_note": note,
        "rows_returned": len(rows),
        "rows": rows,
        "guidance": guidance,
    }, "usage": usage_summary(job)})


def cmd_search(args):
    project = resolve_project(args.project)
    client = bigquery.Client(project=project)
    params = [bigquery.ScalarQueryParameter("keyword", "STRING", args.keyword)]
    if args.dataset:
        if not IDENT_RE.match(args.dataset):
            fail(f"invalid dataset identifier: {args.dataset!r}")
        source = f"`{project}.{args.dataset}.INFORMATION_SCHEMA.COLUMNS`"
        project_filter = ""
    else:
        region = args.region or "us"
        if not IDENT_RE.match(region):
            fail(f"invalid region: {region!r}")
        source = f"`region-{region}.INFORMATION_SCHEMA.COLUMNS`"
        project_filter = "AND table_catalog = @project_id"
        params.append(bigquery.ScalarQueryParameter("project_id", "STRING", project))

    sql = f"""
        SELECT table_catalog, table_schema AS dataset_id, table_name, column_name,
               data_type, is_nullable, is_partitioning_column, clustering_ordinal_position
        FROM {source}
        WHERE (
            LOWER(column_name) LIKE CONCAT('%', LOWER(@keyword), '%')
            OR LOWER(table_name) LIKE CONCAT('%', LOWER(@keyword), '%')
        )
        {project_filter}
        ORDER BY table_schema, table_name, column_name
        LIMIT 200
    """
    job_config = bigquery.QueryJobConfig(query_parameters=params)
    job = client.query(sql, job_config=job_config)
    rows = [dict(r.items()) for r in job.result()]
    emit({"data": rows, "usage": usage_summary(job)})


def cmd_query(args):
    if args.file:
        with open(args.file) as f:
            sql = f.read()
    else:
        sql = args.sql
    if not sql or not sql.strip():
        fail("no SQL provided (--sql or --file)")

    reason = destructive_reason(sql)
    if reason and not args.dry_run and not args.confirm_destructive:
        fail(
            f"statement looks like '{reason}' (mutating/destructive). "
            "This requires explicit user confirmation in the chat before running — "
            "re-run with --confirm-destructive only after the user has approved this exact "
            "statement. Use --dry-run first to show cost/row impact without that flag."
        )

    project = resolve_project(args.project)
    client = bigquery.Client(project=project)
    max_results = min(max(args.max_results, 1), 10000)

    job_config = bigquery.QueryJobConfig(dry_run=args.dry_run)
    job = client.query(sql, job_config=job_config)

    if args.dry_run:
        emit({"data": {
            "dry_run": True,
            "bytes_processed": job.total_bytes_processed,
            "gigabytes_processed": round((job.total_bytes_processed or 0) / 1e9, 4),
            "destructive_statement_detected": reason,
        }, "usage": usage_summary(job)})
        return

    result_iter = job.result(max_results=max_results)
    schema = [{"name": f.name, "type": f.field_type} for f in result_iter.schema]
    rows = [dict(r.items()) for r in result_iter]
    emit({"data": {
        "job_id": job.job_id,
        "rows_returned": len(rows),
        "schema": schema,
        "rows": rows,
    }, "usage": usage_summary(job)})


def main():
    parser = argparse.ArgumentParser(description="BigQuery exploration/query tool")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("list-datasets", help="List datasets in a project")
    p.add_argument("--project")
    p.set_defaults(func=cmd_list_datasets)

    p = sub.add_parser("list-tables", help="List tables/views in a dataset")
    p.add_argument("--dataset", required=True)
    p.add_argument("--project")
    p.set_defaults(func=cmd_list_tables)

    p = sub.add_parser("dataset-info", help="Dataset metadata: location, labels, expiration")
    p.add_argument("--dataset", required=True)
    p.add_argument("--project")
    p.set_defaults(func=cmd_dataset_info)

    p = sub.add_parser("schema", help="Table schema, row/byte counts, partitioning")
    p.add_argument("--table", required=True, help="dataset.table or project.dataset.table")
    p.add_argument("--project")
    p.set_defaults(func=cmd_schema)

    p = sub.add_parser("preview", help="Sequential first rows from storage (not a query)")
    p.add_argument("--table", required=True)
    p.add_argument("--project")
    p.add_argument("--limit", type=int, default=10)
    p.set_defaults(func=cmd_preview)

    p = sub.add_parser("sample", help="TABLESAMPLE SYSTEM read with partition-aware pruning")
    p.add_argument("--table", required=True)
    p.add_argument("--project")
    p.add_argument("--columns", help="comma-separated column paths; omit for SELECT *")
    p.add_argument("--pct", type=float, default=1.0)
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--partition-scope", choices=["auto", "lookback", "latest_partition", "none"], default="auto")
    p.add_argument("--lookback-days", type=int, default=7)
    p.set_defaults(func=cmd_sample)

    p = sub.add_parser("search", help="Find tables/columns by keyword via INFORMATION_SCHEMA")
    p.add_argument("--keyword", required=True)
    p.add_argument("--project")
    p.add_argument("--dataset", help="limit search to one dataset (faster)")
    p.add_argument("--region", default="us")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("query", help="Run SQL (SELECT/DDL freely; DML/DROP/etc. require --confirm-destructive)")
    p.add_argument("--sql")
    p.add_argument("--file", help="read SQL from a .bqsql/.sql file instead of --sql")
    p.add_argument("--project")
    p.add_argument("--max-results", type=int, default=1000)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--confirm-destructive", action="store_true",
                   help="required to execute DELETE/UPDATE/DROP/TRUNCATE/ALTER/MERGE/CALL/INSERT/CREATE OR REPLACE — only pass after the user has explicitly approved this statement")
    p.set_defaults(func=cmd_query)

    args = parser.parse_args()
    try:
        args.func(args)
    except SystemExit:
        raise
    except Exception as e:
        fail(f"{type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
