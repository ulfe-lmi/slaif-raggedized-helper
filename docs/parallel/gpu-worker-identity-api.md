# Raw GPU worker identity

`predict(prepared)` revalidates a current-process `PreparedLaunch` and returns immutable canonical record bytes and a domain-separated fingerprint. It does not launch a process or take ownership of the launch, artifacts, or reservation. `validate_record` checks persisted canonical structure and returns its fingerprint; it does not establish live ownership or observed readiness. A record is not an authorization or capability.

The schema identifies the raw FP16 CLS worker, its admitted semantic space and inventory, policy, device configuration, explicit driver bytes, pinned Python, profile metadata, and relevant code. Instance values such as nonce, PID, inode, descriptor, capsule path and plan ID are excluded. A private null-device fixture records null for the observed NVIDIA rdev; it is not a hardware observation. The profile binds selected lock and package name/version metadata, not all package bytes, launcher or system libraries. Hardware qualification remains unknown.

`observe(worker)` depends on the private parent registry and layout, including its retained lock and immutable ready snapshot. It returns a distinct immutable observed value with canonical ready-binding bytes after validating the actual registered live owner and independently derived ready binding. Observation describes only that boundary, not future liveness or a completed forward. Neither prediction nor a serialized record substitutes for observation at the relevant boundary.

Native-text receipts, normalization, durable jobs and controller, current rights, parity, hardware, security and license evaluation, and full merged-SHA independent audit remain separate gates. This is not a complete GPU execution contract.

## Offline batch first-byte allowance

For a private offline batch launch, an operator can pass
`wire.Policy(batch_first_idle_seconds_v1=N)` as the explicit `wire_policy`
when preparing the launch. The value is an exact integer in seconds from
`io_seconds` through 300. The default integer zero omits the field from
canonical startup and identity records, preserving the legacy policy map
and digest. A wire or record map containing explicit zero is refused.

After READY, the child uses the allowance only while waiting for the first
byte of the first request. The first byte starts one ordinary `io_seconds`
frame-transfer deadline. Later bytes cannot renew it, and later requests use
the ordinary whole-frame deadline. Bootstrap, readiness, writes, byte and
call budgets, the absolute watchdog and the parent lifetime keep their
existing limits.

The explicit value binds the startup map, launch plan, policy digest,
predicted record and live observed identity. READY binds the same policy
digest. Code identity still hashes the actual source. The option has no
public runtime activation. Synthetic tests cover protocol behavior and
identity agreement. Offline startup timing and hardware qualification remain
unmeasured by those tests.
