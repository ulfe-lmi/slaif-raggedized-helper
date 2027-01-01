# Isolated GPU text embedding bridge

`predict(prepared, tokenizer_runtime)` returns a frozen `PlannedContract`: canonical execution bytes and fingerprint, detached native runtime bytes, space and definition identifiers, and the intended GPU/FP16 execution fingerprint. It revalidates prepared inputs without starting a model or worker. `validate_record(execution_record, native_runtime_record)` validates declarations only; it cannot establish live ownership or current authorization. The execution record is limited to 32768 bytes and the detached native record to 131072 bytes.

`GPUTextEmbeddingSession(worker, tokenizer_runtime)` borrows an actual live parent, its prepared launch and caller reservation. The session owns its independent native tokenizer worker and private artifact. Inference dispatch uses the guarded class methods on the retained owners, so instance-level method shadows cannot supply IDs or vectors. `encode(texts)` returns a frozen `EncodedBatch` containing immutable normalized FP32 vectors, ordered native receipts, and both identity records. It accepts bounded raw strings without prefixing, truncation, padding or GPU-side retokenization. `close()` drains only the native owner; the caller retains responsibility for its parent and reservation. Pending cleanup must be explicitly drained through the retained owner. The caller must establish current content rights before providing text.

The bridge can send adjacent complete ordinary JSON request lines in one
indivisible nonblocking write to the pinned native input pipe. The combined
bytes, including every terminating LF, must fit the observed `PC_PIPE_BUF`
bound. Each text still counts as a separate call against the existing
input and output budgets. The bridge checks one response per text in order
under one original request window capped by the native worker's lifetime.
Single requests and individual lines larger than the atomic bound use the
original scalar path within its normal limits.

The bridge rechecks current owners before each native exposure, including
after any required native renewal. It checks them again before and after
the GPU forward and after normalization. A refused group yields no partial
result, and the bridge does not retry any part of it. The worker protocol,
CPU contract, native code and timeout limits stay as before.

The updated bridge source changes the full execution record. Obtain a fresh
prediction and operator approval before using it. See the
[worker identity guide](gpu-worker-identity-api.md). Earlier journal uncertainty
remains unresolved. The grouped write carries no performance guarantee.

The intended execution fingerprint describes the declared GPU/FP16 definition. The full record binds the software composition and does not certify actual precision, model quality, hardware, runtime compatibility, security, license, authorization or durable completion. Real model and GPU qualification remain separate work.
