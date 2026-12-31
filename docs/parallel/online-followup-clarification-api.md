# Bounded follow-up clarification result

The admitted follow-up with an unresolved referent releases one
finite `clarification_required` answer result through the existing
admitted answer route. The server owns the outward response,
request and snapshot identities. The model disclosure is the exact
finite JSON object `{"status": "clarification-required",
"citations": []}`: one object, no duplicate fields, no extra
fields, and the exact empty citation list; any other shape, status
or citation list refuses behind the fixed result outcome before
any usable response.

The outward result uses the existing common answer response field
set of 16.3: `request_id`, `snapshot_id`, `status`, `answer`,
`citations`, `retrieval_mode`, `degraded`, `limitations`, `usage`
and `timings_ms`. The clarification result carries
`status: "clarification_required"`, `answer: null`,
`citations: []`, `retrieval_mode: null`, `degraded: null`, the
single fixed limitation `unresolved_referent`, and the fixed
explicit-absence `usage` and `timings_ms` objects. It contains no
model-provided text: the model supplies neither answer text,
citation content nor the limitation value, and the limitation
label is a fixed content-safe vocabulary entry.

The disclosure is valid only on the admitted follow-up path: an
admitted conversational history is required, and the same
disclosure on an ordinary request with no admitted history refuses
with the fixed result outcome, so the existing ordinary response
contract and the original trusted instruction bytes are unchanged.
The fixed trusted follow-up instructions - the original bytes as
an exact strict prefix plus the one disclosure sentence, sent only
with an admitted history - establish the disclosure shape, the
strict decoding enforces it, and the ordinary no-history request
keeps its original trusted instruction bytes.

The result rides the existing no-answer carrier and is released
under the same held snapshot and original end with the existing
terminal policy and deadline checks. The terminal release cut
validates the complete staged document against the candidate's own
status: the exact fixed top-level field set, the trusted held
snapshot identity, the matching original server request identity,
the candidate's own successful no-answer status with its fixed
limitation value, the null answer, the empty citations and
retrieval mode, the null degradation flag, the fixed explicit-
absence usage and timings objects, and the complete fixed
no-answer limitation values - the clarification result carries
exactly its fixed limitation, and the insufficient result carries
no limitation or exactly one fixed observed insufficient reason,
never the clarification label.

The current retrieval path supplies no further round in this
slice: one ordinary retained search, one guarded semantic call and
zero address writes for the clarification result, with no new
caller input field, provider call, resource control, rewrite or
second retrieval or generation round. An ordinary insufficient
response remains its existing outcome, and a pre-generation
insufficient pack continues to return before the gateway. Caller
history remains conversational input and is never supplied as
source evidence.
