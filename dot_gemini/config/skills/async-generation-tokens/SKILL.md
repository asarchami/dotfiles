---
name: async-generation-tokens
description: Use when wiring an async request whose reply lands in shared UI or application state — modals, detail panels, search-as-you-type, tab switches, streaming LLM replies, any fetch-then-render where the user can move on before the reply arrives. Covers why cancellation alone is insufficient and how generation tokens fix it.
---

# Generation tokens for in-flight async work

**An in-flight async job needs a generation token, not just a cancel.**

## Why cancel is not enough

Cancelling a context does not recall a reply already on its way. The request was
sent; the response is in the network stack, the channel buffer, or the event
queue. Cancellation stops *waiting* for it. It does not stop it *arriving*.

So the sequence is:

1. User opens item A. Request A goes out.
2. User closes it and opens item B. Context A is cancelled. Request B goes out.
3. Reply A arrives and is written into the shared state slot.
4. The UI now shows A's answer under B's heading.

This is worse than a crash. A crash is unmistakable; this reads as a plausible
result for the wrong thing, and the user acts on it.

## The fix

Keep a monotonic counter in the owning state:

- **Increment it** on every cancel, close, navigation, or new request — anything
  that means "whatever is in flight is no longer wanted."
- **Capture the current value** when dispatching the request.
- **Compare on arrival.** If the reply's captured token no longer matches the
  current counter, discard it silently. Do not render it, do not store it, do not
  log it as an error — it is not an error, it is a stale answer.

```
m.generation++                    // on cancel / close / new selection
gen := m.generation               // captured at dispatch
// ... async work ...
if reply.gen != m.generation { return nil }   // on arrival: drop it
```

Cancel the context *as well* — that frees the resource and stops the work early
where the backend supports it. The token is what protects correctness; the cancel
is what saves money.

## Where this shows up

Any place a slower reply can overtake a faster one into the same slot: modals and
detail panes, typeahead search, tab or route switches, streaming token handlers,
polling loops restarted with new parameters, debounced validation. If two
requests can be in flight against one rendering slot, you need the token.
