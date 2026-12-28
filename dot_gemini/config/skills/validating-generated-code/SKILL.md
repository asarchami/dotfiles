---
name: validating-generated-code
description: Use when code produced by a model, template, or codegen step is about to be written to disk, applied as a patch, or executed — AI fix suggestions, scaffolding, automated refactors, migration scripts. Covers mechanical validation before the write, atomic application, and why undo is not a substitute.
---

# Validating generated code

A model returning plausible-but-broken code is the **normal** failure mode, not
the exceptional one. Plan the pipeline around that fact rather than around the
happy path.

## The rule

**Nothing unverified reaches disk.** Every language worth generating code in
ships a parser in its standard library or as a one-line dependency. Use it.
Refusing a bad suggestion is strictly better than applying one and relying on
undo — especially since undo is usually in-memory and dies with the process.

## The pipeline

Stage it so each step can fail closed:

1. **Read** — extract the exact span you are replacing, and hash the file. The
   hash is what lets you detect that the file changed underneath you between
   request and apply.
2. **Request** — call the generator.
3. **Validate the fragment** — parse it. Go: `go/parser`. Python: `ast.parse`.
   TypeScript: the compiler API, or at minimum a bracket-balance check. For
   anything without a parser to hand, bracket/quote balance is the floor, not the
   ceiling.
4. **Splice** — insert into a copy of the file in memory.
5. **Validate the whole file again** — this is the step people skip. A fragment
   that parses standalone can still break the file it lands in: a stray closing
   brace, a duplicate declaration, an import that was in scope in the fragment
   but not the file.
6. **Apply atomically** — write to a temp file in the same directory, then
   rename. Preserve the original file mode. A partial write on a crash is worse
   than no write.
7. **Re-measure** — run the build/test/lint gate and report the delta. "It
   applied" is not "it worked".

## Choosing the scope to replace

Function-level replacement is cheaper and safer to validate than whole-file, but
it is wrong in several cases. Escalate to whole-file when:

- the finding spans multiple declarations (e.g. cross-file duplication)
- the language is indentation-significant, where a fragment's meaning depends on
  the column it lands in
- the span's closing line has a tail after it (`}` followed by more code)
- the span contains nested declarations

**Re-verify the scope decision against the real file content rather than
trusting the caller's claim about it.** The caller computed its scope from
metadata; the file on disk is the truth.

## Prompting for it

Tell the generator the constraints it will actually be checked against — the
exact span boundaries, that the reply must parse standalone, and that it must not
introduce imports. Then check anyway.
