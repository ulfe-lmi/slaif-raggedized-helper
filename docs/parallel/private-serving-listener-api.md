# Private serving listener — opt-in local loopback listener (objective 014)

`PAR-014-PRIVATE-SERVING-LISTENER-A` adds the first private serving
listener establishment layer: an optional strict configuration entry
and its explicit bind/listen owner.

## Configuration (`serving_listener`, optional)

Absent means no serving listener is selected; the existing example
configuration loads unchanged with no listener.  Present, it is one
typed entry with `extra='forbid'` and three required fields:

- `host`: the literal `127.0.0.1` itself, admitted as the exact
  string primitive (no hostname, no other address, no bytes or
  number; architecture 13.1 private-start boundary).  The generated
  schema carries the finite const, not a general string;
- `port`: an exact integer in `0..65535`; `0` requests an
  operating-system-selected test port, observed by the caller through
  `getsockname()` on the handed-off socket;
- `backlog`: an exact integer in `1..128`, the documented finite
  bound for this first private listener (architecture 19.5 finite
  limits, 20.1/20.3 validated configuration and explicit socket
  limits).

Errors are bounded fixed templates without supplied values; loading
performs no socket operation and no name resolution.  The generated
JSON schema (`config/schema/app-config.schema.json`) follows the
normal deterministic format.

## Ownership (`private_online_listener.bootstrap_private_listener`)

- re-admits the exact configured primitive before any socket
  construction: a foreign or incomplete typed setup keeps the fixed
  setup refusal with no socket;
- binds the exact configured local address before `listen`, with the
  admitted finite backlog;
- keeps a socket-construction fault inside the same fixed
  content-free refusal vocabulary;
- owns rollback until handoff: exactly one cleanup on every
  partial-setup outcome; an ordinary cleanup fault keeps the
  in-flight fixed failure, and a setup interruption - any non-
  Exception BaseException - keeps its primary identity even when
  the one cleanup also reports an interruption;
- hands the successfully listening socket to its trusted caller,
  which owns acceptance and closure after the handoff.

## Accept (`private_online_listener.accept_private_peer`)

`PAR-014-PRIVATE-SERVING-ACCEPT-A` adds one bounded accept step to the
same private listener owner:

- re-admits the caller-owned loopback listening socket - stream shape,
  exact 127.0.0.1 local address and listening state - and a separate
  trusted finite absolute monotonic accept end before any wait; the
  accept end governs the listener wait only and does not create the
  subsequent request's operation end;
- re-admits the freshly sampled positive remaining duration before the
  single nonblocking timeout mutation and re-checks the original end
  after it, so a crossed end - even between admission and setup -
  keeps the fixed spent refusal with no accept call and a queued peer
  untouched;
- derives the bounded readiness wait from the original end after
  setup, so the original end governs the wait even after setup has
  consumed part of the remaining interval, without a second relative
  timeout mutation opening the accept wait; a post-setup or
  readiness-return interruption keeps its identity with the one
  restoration attempt; the original end is re-observed on the
  readiness return, so a crossed end keeps the fixed spent refusal
  with no accept call and a queued peer untouched;
- keeps the listener caller-owned on every outcome, with no implicit
  bind or close at this boundary, and gives the single nonblocking
  timeout mutation exactly one restoration attempt, armed before the
  timeout mutation itself; an unrepresentable finite wait - one
  outside the platform time range - in the readiness wait stays
  inside the fixed setup refusal with no lower-level context; on the
  successful outcome an ordinary restoration fault withholds the
  provisional peer with the fixed refusal, and the original end must
  still hold, observed immediately before handoff, before a peer is
  handed off;
- returns the fixed typed timeout result with no peer for a timed-out
  or not-ready wait - including an accept that reports no ready peer,
  a timed-out wait or the nonblocking state - and one fixed
  content-free typed failure for an ordinary accept fault, with no
  lower-level context and no value escaping;
- keeps a newly accepted peer locally owned until a successful
  once-transfer handoff: the prospective result is constructed inside
  the owned peer span, and when the successful-state restoration
  failed or the original end crossed before handoff the prospective
  result is withheld and the peer is closed exactly once with no
  usable peer released; the original non-Exception interruption keeps
  its identity across the one owned cleanup while an ordinary cleanup
  fault keeps the in-flight fixed failure.

The accept step carries no request, profile, readiness or transport
work; the connected-request implementation and the later CLI process
owner proceed in their own scopes.

The establishment layer carries no request, profile, readiness or
transport work; the accepted-connection implementation and the later
CLI process owner proceed in their own scopes.  All evidence is
synthetic and offline (process-local loopback); Baseline NOT_RUN,
DHA NONE.
