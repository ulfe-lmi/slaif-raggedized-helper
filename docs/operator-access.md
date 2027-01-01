# Set document access for two users

Use this guide with an approved local original store and a private serving
configuration. The example uses synthetic documents and application principals.

## Get the document rule values

Use [source rule](parallel/source-cli-api.md#read-a-document-rule) with an
approved absolute store path and the known revision ID, including its
`sha256:` prefix. The command verifies the existing original and returns the
logical document ID, revision ID and bare scope digest. Protect this operator
metadata. The command confers no source access.

```sh
raggedized source rule --store ABSOLUTE --revision REVISION
```

The Python equivalent below returns the logical document ID and the pair for
`DocumentRule.admitted`. Pass the same approved store path and known revision
ID to the function.

```python
import time

from slaif_raggedized_helper import provenance_records, schema
from slaif_raggedized_helper.source_admission import OriginalStore


def document_rule_values(store_path, revision_id):
    end = time.monotonic() + 30.0
    store = OriginalStore._open_existing(str(store_path), end=end)
    interrupted = False
    try:
        scope, = provenance_records.catalog((store.inspect(revision_id),))
        digest = schema.fingerprint(
            {"kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json")}
        ).removeprefix("sha256:")
    except BaseException as error:
        interrupted = not isinstance(error, Exception)
        raise
    finally:
        try:
            store.close()
        except BaseException:
            if not interrupted:
                raise
    if not time.monotonic() < end:
        raise ValueError("Source rule deadline expired")
    return scope.document_id, (scope.revision_id, digest)
```

The logical ID comes from the source record. The revision ID identifies the
immutable revision and retains its prefix. The unprefixed digest identifies
the canonical scope, which includes the document, revision, corpus, version,
labels, processing approval and redistribution rights. A file checksum
identifies the original bytes. Two records can share those bytes and still
have different source revisions and scopes.

## Set grants and document rules

Both documents are in corpus `manuals` at version `v1`. Each document has a
policy-wide rule containing its exact revision and scope digest. Both
principals have the operations `answer`, `search` and `sources:read` and grants
for `manuals` and `v1`. The principals differ in their label grants.

| Application principal | Granted labels | `quick-reference` requires `staff` | `maintenance` requires `staff` and `maintenance` |
| --- | --- | --- | --- |
| `reader` | `staff` | In scope | Out of scope |
| `technician` | `maintenance`, `staff` | In scope | In scope |

The policy matches each application bearer to its own principal and SHA-256
verifier. The launcher requires `search` and `sources:read` together for search,
`answer` and `sources:read` together for answers, and `sources:read` for direct
source reads. Use separate application bearers for the two principals.
The configured SLAIF API Gateway identity handles generation routing, quotas
and usage accounting. Application identity controls access to the corpus.

The reader needs a matching corpus and explicit version plus every label on
the document. The policy-wide document rule must also admit the exact
revision and scope pair. Matching the rule alone confers no principal grant.
The selected snapshot bounds query results, and caller-supplied query filters
can narrow that scope further.

Keep principal IDs, document IDs, operation tuples, each grant vector and
each document's pair tuple strictly sorted and free of duplicates. Keep
principal verifiers distinct. The [typed policy contract](parallel/supplied-policy-primitives-v1.md)
and [wire contract](parallel/supplied-policy-wire-v1.md) define the input order
and bounds.

## Export the ordered policy

The trusted operator runs this example with
`slaif_raggedized_helper.private_operator_policy` available in the Python
environment. Pass the two results from `document_rule_values` and the distinct
preprovisioned 32-byte verifier digests for the reader and technician.

```python
from slaif_raggedized_helper.private_operator_policy import stream_policy
from slaif_raggedized_helper.provenance_records import Grants
from slaif_raggedized_helper.supplied_policy import DocumentRule, PrincipalSpec


def export_manual_policy(quick_reference, maintenance, reader_digest, technician_digest, write):
    operations = ("answer", "search", "sources:read")
    principals = tuple(
        PrincipalSpec(
            name, verifier, operations,
            Grants(schema_version=1, corpora=("manuals",), versions=("v1",), labels=labels),
        )
        for name, verifier, labels in (
            ("reader", reader_digest, ("staff",)),
            ("technician", technician_digest, ("maintenance", "staff")),
        )
    )
    documents = tuple(
        DocumentRule(name, (pair,))
        for name, pair in sorted((quick_reference, maintenance))
    )
    return stream_policy(principals, documents, write)
```

The trusted external owner passes the `write` method of a dedicated temporary
binary file in a protected directory. Each write must acknowledge the full
chunk length as a built-in integer. The function returns only the verified
`policy_id` with its `sha256:` prefix. A write acknowledgment establishes
neither durability nor selection.

Keep the temporary file in an owner-controlled context that closes and
discards it on every exit. Use its contents only after the export and the
owner's file operations succeed. A short write, error or interruption discards
the entire output. Only the trusted owner reads the complete protected bytes
for the installation and selection calls below. Keep verifiers and output
out of logs.

## Select the first empty policy

Use the private Python initializer only on an offline, operator-controlled
policy root that you independently know is freshly provisioned and has never
been used. A missing `current-policy.json` establishes neither freshness nor
permission to recover a prior selection. Use the existing private Python
interfaces and leave selector creation to the initializer.

Pass the approved absolute policy directory and a protected temporary
directory to this function. Generation 1 admits nobody.

```python
from tempfile import TemporaryFile

from slaif_raggedized_helper.private_operator_policy import stream_policy
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import install_policy_payload
from slaif_raggedized_helper.private_policy_selection import _initialize_empty_policy


def select_first_empty_policy(policy_directory, temporary_directory):
    with TemporaryFile(mode="w+b", dir=temporary_directory) as sink:
        policy_id = stream_policy((), (), sink.write)
        sink.seek(0)
        wire_bytes = sink.read()
        install_policy_payload(wire_bytes, directory=policy_directory)
        receipt = _initialize_empty_policy(wire_bytes, directory=policy_directory)
        observed = PolicyCaptureReader(policy_directory).read_selection()
        if (
            receipt.generation != 1
            or observed.generation != receipt.generation
            or observed.wire_sha256 != receipt.wire_digest
            or observed.wire_bytes != len(wire_bytes)
            or policy_id != "sha256:" + observed.wire_sha256
        ):
            raise RuntimeError("First policy selection readback did not match")
        return observed.generation
```

The temporary context discards unsuccessful output, including after a short
write or interruption. If installation, selection or readback has an
ambiguous effect, stop and have the trusted operator reconcile the state
before any further write. Never retry automatically. After verified first
selection, use the ordinary update steps below.

## Install and select the supplied policy

A trusted operator supplies complete canonical policy bytes from an approved
owner tool. The current CLI covers source inspection and rule lookup. Its policy setup
boundary is the private Python input API for owner-supplied bytes.

1. Pass the exact bytes to
   [`install_policy_payload`](../src/slaif_raggedized_helper/private_policy_payload.py)
   with the approved absolute policy directory. The installer admits the bytes
   and verifies the immutable digest-named payload.
2. On a root with a valid existing `current-policy.json`, pass the same bytes
   and directory to
   [`select_installed_policy`](../src/slaif_raggedized_helper/private_policy_selection.py).
   Selection verifies the installed payload and advances the current generation
   by one, even when reselecting identical bytes. Initial generation setup is
   separate from this update.
3. Check the returned generation and wire digest against
   [`PolicyCaptureReader.read_selection`](../src/slaif_raggedized_helper/private_policy_capture.py)
   on the same root. Keep the root and its parent path under trusted operator
   control, with policy files and application verifiers protected from
   untrusted access or writes. The serving configuration supplies this root.

## Read a citation after access changes

A forwarded source path identifies a revision or a registered span. Each GET
uses the recipient's application bearer and checks current `sources:read`
rights, scope and the exact document rule again. Withdrawing a principal's
grant or removing the exact pair takes effect at the next authorization
check. Removing a policy-wide pair withdraws that revision for every
principal. In the example, the reader's test request for the maintenance
excerpt receives the ordinary `404 source-unavailable` response, just as a
missing excerpt does. A recipient with current matching rights can use the
same path while the addressed source remains available.

See the [private API routes](api.md#routes) and
[operator prerequisites](api.md#operator-prerequisites-and-runtime-limits)
for request handling and serving requirements.
