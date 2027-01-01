# External tool requirements

Ordinary native text ingestion needs neither tool below. Poppler has a private
offline citation-page preparation primitive. The private offline Office helper
converts approved DOCX, PPTX and XLSX to provisional PDFs for inspection.
Native Office ingestion and citations are outside this helper's scope.
Enablement and qualification are separate for each capability.

| Optional capability | System package | Executable and purpose | Read-only version probe |
| --- | --- | --- | --- |
| Offline PDF citation-page preparation | Poppler (`poppler-utils`) | The fixed Linux profile uses `/usr/bin/pdftoppm` to render one approved original page at 72 DPI. | `/usr/bin/pdftoppm -v` |
| Office-to-PDF conversion | LibreOffice (Debian/Ubuntu examples: `libreoffice-writer`, `libreoffice-impress`, `libreoffice-calc`) | `soffice --headless` is used for the qualification smoke check. The private helper uses fixed `/usr/lib/libreoffice/program/oosplash`. | `soffice --version` |

See the [ingestion guide](../ingestion.md) for implemented input paths,
including native PDF text extraction.

## License and distribution review

An operator may need to provision an independent CLI that exchanges ordinary files
with the application. Such a tool may have different license terms from libraries
imported or linked in the application process. A subprocess boundary by itself
confers no automatic license exemption. Check the actual relationship and the terms
of the exact builds. [GPLv3 section 5](https://opensource.org/license/GPL-3.0)
discusses separate and independent works in an aggregate as one example.

Review redistribution separately when a tool or library ships in a wheel,
image, installer or other distribution. Check any modifications and applicable
notice and source obligations. The [existing dependency policy and open gates](../../THIRD_PARTY_NOTICES)
and the [exact renderer audit requirements](../../ARCHITECTURE.md#24-licensing-and-reproducibility)
continue to govern qualification. This inventory provides no license approval
or platform exception.

## Qualification before use

- Provision approved builds through controlled operator setup. Record the
  resolved executable, version, package origin and conversion settings.
  A version probe establishes executable availability and reported version only.
  Before enabling an Office format, run a separate conversion smoke check on
  a synthetic fixture for that format and verify the resulting PDF. A passing
  `soffice --version` probe can coexist with a missing Calc component.
- Run conversions in an isolated, unprivileged workspace with read-only inputs,
  private output and temporary directories, and a private LibreOffice profile
  per job. Disable network access and apply wall-time, CPU, memory, process,
  output-size and page or image limits.
- Preserve the original bytes and revision. Record the source page, slide or
  sheet and its mapping to derivative PDF pages and image geometry. Check
  conversion fidelity, including page order, missing content, fonts, clipping
  and spreadsheet pagination. Hold uncertain or incomplete results for review.
- Apply explicit retention rules to outputs and temporary artifacts. Verify
  source rights and current access permissions for originals and derivatives
  before any model exposure. The
  [visual provenance and authorization requirements](../../ARCHITECTURE.md#18-visual-documents-and-visual-answers)
  apply to later use.

## Offline citation-page preparation

The [private render process](../../src/slaif_raggedized_helper/private_page_render_process.py)
and [PNG validator](../../src/slaif_raggedized_helper/private_page_render_png.py)
are building blocks for preparing one full, uncropped citation page. The
application requires separate enablement, operator approval and integration
for any use. [Provision approved citation pages](../api.md#provision-approved-citation-pages)
describes the checked inventory handoff and independent authorization at read
time.

The fixed profile requires Linux x86_64 with working user, PID, network, IPC
and UTS namespaces, `/usr/bin/prlimit`, `/usr/bin/bwrap` and an installed
regular executable at `/usr/bin/pdftoppm`. The process verifies the executable
before launch and mounts its private copy and the supplied PDF read-only.
Its read-only runtime mounts are `/usr/lib/x86_64-linux-gnu`, `/usr/lib64`,
`/etc/fonts`, `/usr/share/fonts`, `/usr/share/fontconfig` and
`/usr/share/poppler`. After those runtime mounts, the sandbox adds a
read-only bind of the single fixed file with
`--ro-bind /usr/bin/prlimit /prlimit`.
The sandbox clears the inherited environment, drops capabilities, and
disables nested user namespaces. It uses a private
temporary workspace, with `LANG=C`, `HOME=/tmp` and `XDG_CACHE_HOME=/tmp`
inside the sandbox.

| Boundary | Fixed profile |
| --- | --- |
| Input | Immutable PDF bytes, 1–2,000,000 bytes. One integer page number, 1–32 inclusive. The executable is capped at 8 MiB and checked against an independently approved lowercase 64-digit SHA-256 digest. |
| Render | One complete page at 72 DPI. The same index sets the first and last page. Single-file PNG output goes to stdout, with no output prefix. |
| Time | One finite absolute monotonic deadline, at most 30 seconds ahead at entry. Verification, execution, cleanup and PNG validation share the original cutoff. An expired operation cannot return success. |
| Trusted setup and inherited limits | Outer `/usr/bin/prlimit` applies 5 CPU seconds, 256 MiB address space, 32 open file descriptors, the per-file output cap and disabled core dumps before it runs `/usr/bin/bwrap`. The sandbox temporary filesystem is 16 MiB. The setup command adds no real-user process-count limit. |
| Renderer process limit | In the same sandbox, `/prlimit --nproc=1 --` sets both soft and hard `RLIMIT_NPROC` to one immediately before executing the renderer. |
| PNG material | 33–3,145,710 bytes, inclusive. The upper bound also applies to per-file output. Each dimension is 1–8,192 pixels and the image is at most 16,777,216 pixels. |
| PNG structure | Non-interlaced 8-bit RGB. The validator checks chunk CRCs, one complete compressed row stream with exactly (height × (1 + 3 × width)) filtered bytes, and filter values 0–4. The only optional metadata chunk is `pHYs` before image data, with equal axes at 2,834 or 2,835 pixels per metre. The stream ends at `IEND` with no trailing bytes. |

Inside the sandbox, the fixed argument sequence is shown below. Both
instances of `PAGE` stand for the same validated page number. The runner
passes an argument vector directly without a shell or caller-supplied paths.

```text
/prlimit --nproc=1 -- /pdftoppm -png -r 72 -f PAGE -l PAGE -singlefile /input.pdf
```

On Linux, `RLIMIT_NPROC` limits creation of tasks, including threads, using
the kernel's accounting for the caller's real user ID. It is not a private
PID namespace quota. Applying it at the renderer boundary avoids rejecting
sandbox setup solely because the original real user already has 1,024 tasks.
Concurrent tasks and host limits can still affect launch. An ordinary
setup or render failure returns the same content-free refusal without a
retry or fallback.

Before any use, the operator checks the following.

1. Independently record and approve the installed binary's exact SHA-256,
   package origin and version. Retain the approved values separately from the
   render inputs. A version probe establishes availability and reported
   version only.
2. Record a runtime manifest for the exact isolation command, mounts and
   trusted builds of `prlimit` and `bwrap`, along with the dynamic loader,
   libraries, fonts, font configuration and Poppler data builds. Review their
   pins, origins, namespace support and applicable license terms. The renderer
   hash covers the executable copy only. Reapprove the runtime manifest for
   this command change before use.
3. In the approved isolated runtime, verify a known synthetic fixture against
   its expected page, dimensions and PNG digest. Check complete PNG validity
   and full-page provenance, including orientation, geometry and fidelity.
   Repeat qualification for changed runtime inputs.
4. Approve the verified original revision, its processing and use rights, and
   the exact page and resulting PNG before inventory handoff. Preserve the
   original and renderer provenance. Current access and explicit redistribution
   permission still apply at release.

The operator owns binary and runtime installation, the above approvals and
binding the resulting PNG to trusted original evidence. These private
primitives supply no model, route, service, production or distribution approval.

### Prepare an inventory from approved stored PDF pages

Use `prepare_rendered_page_inventory` in a build that includes the batch
helper. This private Python operation runs offline. Trusted operator code
supplies the absolute path to the existing
original store and a nonempty tuple of approved `(revision_id, page)`
pairs. Choose the exact immutable revisions and one-based page numbers in
advance. The helper has no page discovery step. Each page must be in
`1..32`, and the tuple can contain at most 32 distinct pairs. Supply
independently approved positive integer caps on page count and total PNG
bytes. Boolean values are refused. Each requested page counts toward the
page cap, and each validated PNG contributes its full size to the byte cap
even when PNGs share bytes.

Approve processing and explicit `allowed` redistribution for each original
PDF revision. The helper checks the input shape, root, revision IDs, page
numbers, duplicate pairs, pins, and caller limits before opening the store.
It uses the verified stored original, with the same 2,000,000-byte original
read cap and fixed 72 DPI profile described above. Supply two independently
approved lowercase 64-digit SHA-256 pins. The process verifies the Poppler
executable against `tool_sha256`. The `runtime_sha256` records the approval
of the exact runtime, including the isolation command, trusted helper
builds, libraries, fonts and font configuration. The operator verifies and
approves that runtime separately.

```python
from time import monotonic

from slaif_raggedized_helper.private_page_render import prepare_rendered_page_inventory


def prepare_approved_inventory(
    original_store, approved_pages, *, max_pages, max_bytes, tool_sha256, runtime_sha256,
):
    end = monotonic() + 25.0
    return prepare_rendered_page_inventory(
        original_store,
        approved_pages,
        max_pages=max_pages,
        max_bytes=max_bytes,
        tool_sha256=tool_sha256,
        runtime_sha256=runtime_sha256,
        end=end,
    )
```

The example creates one finite absolute monotonic deadline for the whole
batch, with at most 30 seconds remaining on entry. The same end covers the
verified reads, rendering, PNG validation, inventory assembly and cleanup.
An ordinary failure raises `ValueError` without returning a partial
inventory. Interruption propagates to the caller. Review the rendered pages
and their provenance before handoff.

For one approved page, `render_stored_citation_page` returns the bound PNG
pair. For PNGs already prepared externally, use the existing
[stored or direct-record inventory APIs](../api.md#provision-approved-citation-pages).
Pass an approved inventory to the checked serving entry as described there.
Preparation confers no access. Each page release requires a fresh authorized
original read and current scope checks.

### Literal transcription of an approved page

The private transcription contracts are under separate review for offline,
operator-supervised preparation.

- `private_page_transcription_request.build_page_transcription_request(binding, *, request_id, model, max_output_tokens, deadline_seconds)`
  produces a [`GeneratorRequest`](../../src/slaif_raggedized_helper/schema.py)
  carrying one exact reference from the approved page binding. The route
  must support `TEXT`, `VISION` and `JSON_MODE`.
- `private_page_transcription_output.parse_page_transcription(text)` admits
  one JSON object with exactly `lines` and `unreadable` and returns immutable
  `PageTranscription(lines, unreadable)`. The wire limit is 65,536 UTF-8 bytes.
  `lines` contains 0–256 nonblank strings, up to 1,024 characters per line and
  8,192 UTF-8 bytes in total. Decoded lines may contain no control characters.
  `unreadable` is a strict JSON boolean. An empty array requires `true`.

Copy visible text in reading order, preserving literal quantities and units.
Use `[unreadable]` for illegible portions and set `unreadable` to `true`.
Partial unreadability may set `true` without a marker. Keep the output literal,
without summary, guesses or interpretation. This synthetic example preserves
row order and literal quantities.

```json
{
  "lines": ["Inlet pressure: 2.50 bar", "Outlet pressure: 1.75 bar", "Valve torque: [unreadable] N·m"],
  "unreadable": true
}
```

The builder and parser perform no inference, current authorization,
provenance storage or indexing. The result is a model observation for human
review, never verified native text or authorization. Partial or unreadable
results remain review-only.

#### Prepare and inspect one approved stored page

In a build that includes `private_page_inspection`, use one supervised
call to prepare or reopen a provisional observation and read it back
privately. Supply the trusted stored revision ID, one-based page number,
separate approved original, derived and attempt roots, and independently
approved renderer and runtime pins. The private attempt directory still
has the custody requirements below.

Supply an `ApprovedScanProducer` with the approved model, backend, projector
and producer fingerprints, and explicitly set `observation_format` to
`literal-v1` or `layout-v1`. Use the approved Gateway config, exact transport
and deadline-aware rendered budget. The request ID is an operator-issued
32-digit lowercase hexadecimal value. Pass the original finite absolute
monotonic end with at most 30 seconds remaining. All phases share that
deadline and use tighter cutoffs where applicable.

The trusted supervisor supplies these checks. Each must return exact `True`
within its cutoff.

- `authorize_source(revision_id, page, cutoff)` checks current processing,
  render and source access before any original read or render and across
  the operation.
- `authorize(work, phase, cutoff)` approves the exact work for the applicable
  `retain`, `infer` or `reopen` phase.
- `authorize_inspection(work, manifest_id, cutoff)` separately approves
  private readback of that exact work and retained manifest.

```python
from slaif_raggedized_helper.private_page_inspection import (
    PageInspection,
    prepare_page_inspection,
)
from slaif_raggedized_helper.private_scan_restart import ApprovedScanProducer


def inspect_approved_stored_page(
    originals_root, revision_id, page, *, derived_root, attempt_root,
    tool_sha256, runtime_sha256, producer: ApprovedScanProducer, request_id,
    config, transport, budget, authorize_source, authorize, authorize_inspection, end,
) -> PageInspection:
    return prepare_page_inspection(
        originals_root, revision_id, page, derived_root=derived_root,
        attempt_root=attempt_root, tool_sha256=tool_sha256,
        runtime_sha256=runtime_sha256, producer=producer, request_id=request_id,
        config=config, transport=transport, budget=budget,
        authorize_source=authorize_source, authorize=authorize,
        authorize_inspection=authorize_inspection, end=end,
    )
```

Keep the returned `PageInspection` in the trusted supervisor. Compare its
`observation.transcription` against its full original-page `png`, using
`revision` and `work` to identify the exact source and producer. The
`PageObservation` contains provisional visual transcription. Table and
arrow relationships in layout observations have visual interpretation
origin and need separate verification against the page.

Use the `PreparedPage` receipt for its `work_key`, `manifest_id`, status,
original `request_id` and original nullable `usage`. On `reused` the
receipt still identifies the original retained request and usage. Known
zero remains zero. Reuse and unresolved work allow no second POST.

Current source access and inspection approval must still hold after
readback. A denial then withholds the inspection, even if a preparation
attempt has already been retained. Ordinary refusal raises the content-free
`ValueError("private page inspection refused")`. Nonordinary interruptions
propagate. A refusal after dispatch can still incur usage.

The inspection grants neither fidelity approval nor a place in a serving
roster. Continue with the [independent fidelity review](#inspect-project-or-retain-manually)
and [reviewed roster restart steps](reviewed-scan-answers.md#rebuild-a-reviewed-roster-after-restart)
when separately approved.

#### Observe one page under supervision

The following lower-level recipes remain available as a reference for
supervisors who already hold approved renderer output.

In a build that includes the private observation helper, trusted supervisor
code can use `private_page_transcription.observe_page` for one specifically
approved full page. Supply the verified `OriginalPageImageBinding` and PNG
from the approved renderer, a request ID, a `ModelIdentity` whose name matches
the route and whose adapter is `None` or `gateway-responses`, and the approved
projector fingerprint (`sha256:` followed by 64 lowercase hex digits).

Use an exact `GeneratorConfig` with the approved Gateway route, a positive
`output_reserve_tokens`, `max_retries=0`, and fallback and degradation
disabled. The exact `GatewayTransport` uses the `v1-responses` contract and
the same normalized endpoint. Supply a `GatewayRenderedBudgetRoute` with a
`GatewayRenderedBudgetObserverWithEnd`. The observer must measure the
actual rendered input, including image tokens, under the approved profile.
The budget check includes the requested output reserve.

Use the original absolute monotonic end, a finite float with positive time
remaining of at most 30 seconds. The request uses the lesser of the remaining time and the
configured deadline. The trusted `authorize(binding, cutoff)` callback must
cooperatively check the exact source, image, model use, current selection
and inference rights under that cutoff. Only `True` permits continuation.
Reader grants and inventory membership convey no inference permission.
Authorization is checked before and after image materialization, after
budget admission immediately before dispatch at the clipped end, and
after parsing immediately before return within the original end.

```python
def observe_approved_page(
    binding, png, *, request_id, model, projector_fingerprint,
    config, transport, budget, authorize, end,
):
    from slaif_raggedized_helper.private_page_transcription import observe_page

    return observe_page(
        binding, png, request_id=request_id, model=model,
        projector_fingerprint=projector_fingerprint, config=config,
        transport=transport, budget=budget, authorize=authorize, end=end,
    )
```

The observation requires a successful terminal result for the same request
and Gateway backend, exactly one attempt and no error. The immutable
`PageObservation` binds the page and parsed transcription to the request ID,
backend, model, projector and the schema fingerprint of the fixed first
request text item. It preserves actual nullable usage and has a content-free
representation. Ordinary failures return
no observation and raise `ValueError("private page observation refused")`.
Interruptions propagate. A refusal after possible dispatch or an unknown
completion may still incur charges. Keep known Gateway usage and leave
unknown usage unknown. The helper performs no automatic replay.

The supervisor owns provenance and
[fidelity review](../../ARCHITECTURE.md#18-visual-documents-and-visual-answers)
against the original page before any later use. The helper neither persists
nor indexes the result and does not release it through a service.

#### Retain, inspect and project a reviewed page

##### Prepare or reopen one page

For repeated offline preparation, use `private_page_preparation.prepare_page`
in a build that includes it. Start with one independently approved original
PDF revision and page, verified renderer and runtime pins, and the exact PNG
from that renderer. Use the existing configured Gateway transport and
deadline-aware rendered budget described above. Keep the approved original
store, private Derived Store and attempt directory as separate roles. The
attempt root must be an absolute path to a pre-existing, stable local
directory owned by the process's effective user with mode `0700`. Every
ancestor must be owned by root or that effective user, with group and other
write bits clear. A root-owned sticky directory is the exception to the write
restriction. Every path component must be a directory reached without
following symbolic links. A group-writable project ancestor without that
exception causes refusal even if the final directory has mode `0700`.
Keep the accepted directory and its durable state across invocations and
restarts.

Supply an operator-issued request ID of 32 lowercase hexadecimal digits and
an absolute monotonic `end` with at most 30 seconds remaining. The wrapper
below reuses `prepare_work` to bind the exact page and producer. Each
supervisor check must verify the current original, scope, selection and actual
producer under the supplied cutoff. Require explicit permission to retain
the exact work, send it for inference, or reopen the retained result as
appropriate to the phase. The checks are cooperative and must return exact
`True` for approval.

A first successful call returns a `PreparedPage` with status `retained`.
An authorized reopen returns status `reused` and uses the original attempt.
Both return `work_key`, the original `request_id`, the Derived Store
`manifest_id`, and the original nullable `usage`. Known zero stays zero.
The Derived Store is authoritative for the retained bytes. The receipt is
provisional pending independent inspection and fidelity review.

An unresolved attempt stays reserved and the operation reports an error.
There is one durable attempt per work key, with no automatic replay or
fallback. The legacy Derived Store publication timeout still applies.
If dispatch or publication has an uncertain outcome, keep the same attempt
directory and reservation, and reconcile the existing attempt with available
Gateway receipt evidence and exact stored artifacts through the supervisor.
Do not rotate state or change the request ID to try the work again.

##### Inspect, project or retain manually

`observe_page` returns one provisional observation in memory. An operator
can separately approve private retention and inspect the reopened lines
against the exact original page image. Where the private visual-block
projection helper is included, a further approval can project one retained
page into provenance records for offline use.

For manual accounting in a build with the optional receipt hook, pass
`record_result` to `observe_page`. For an admitted and attributed one-attempt
result, it receives the request ID, exact completion outcome, a copy of the
nullable usage, and the clipped absolute cutoff. It runs once before parsing
and final authorization. It must return exact `True` within the cutoff for the
observation to continue. A recorded result can still be followed by a
refusal. A missing receipt leaves the attempt unresolved and cannot establish
zero usage. Keep the existing attempt for reconciliation.

Prepare the work key from the verified original PDF, page binding and
canonical source scope before dispatch. Independently approve the backend,
model, projector and producer pins. The producer pin covers the actual
build or checkpoint, quantization, template and preprocessing, output limit
and decoding policy. The work key also binds the renderer, original and PNG
digests, page, fixed prompt and parser contract. Request, job and chunk IDs
do not affect it.

Use the example below in trusted Python with an approved original store, a
private Derived Store root and operator-held inputs. `check_current` verifies
the current original bytes, exact derivative access, retention rights and
actual producer for the supplied work and manifest. `review_approves` checks
the external, positive human fidelity review for that exact original revision,
manifest, work key and projection purpose. These cooperative checks must
finish within the supplied absolute monotonic end and return exact `True`.
Keep their policy inputs and the trusted manifest ID outside the store.

```python
from contextlib import closing

from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_page_observation_record import PageWork, page_work_key
from slaif_raggedized_helper.private_page_observation_store import (
    publish_observation,
    read_observation,
)
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore


def prepare_work(
    originals, binding, *, model, backend_fingerprint, projector_fingerprint,
    producer_fingerprint, max_original_bytes,
):
    revision, _ = originals.read_verified(
        binding.source_revision, max_bytes=max_original_bytes,
    )
    (scope,) = catalog((revision,))
    if (
        revision.revision_id != binding.source_revision
        or revision.blob != binding.original_sha256
        or revision.source.media_type != "application/pdf"
        or not scope.processing_approved
        or scope.redistribution_rights != "allowed"
    ):
        raise ValueError("review source refused")
    scope_fingerprint = fingerprint({
        "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
    })
    work = PageWork(
        binding=binding, model=model, backend_fingerprint=backend_fingerprint,
        projector_fingerprint=projector_fingerprint,
        producer_fingerprint=producer_fingerprint, scope_fingerprint=scope_fingerprint,
    )
    return revision, work, page_work_key(work)


def prepare_for_review(
    originals_root, derived_root, attempt_root, binding, png, *, request_id,
    model, backend_fingerprint, projector_fingerprint, producer_fingerprint,
    max_original_bytes, config, transport, budget,
    approve_retention, approve_inference, approve_reopen, end,
):
    from slaif_raggedized_helper.private_page_preparation import prepare_page

    with closing(OriginalStore._open_existing(originals_root, end=end)) as originals:
        revision, work, _ = prepare_work(
            originals, binding, model=model, backend_fingerprint=backend_fingerprint,
            projector_fingerprint=projector_fingerprint,
            producer_fingerprint=producer_fingerprint,
            max_original_bytes=max_original_bytes,
        )

    approvals = {
        "retain": approve_retention,
        "infer": approve_inference,
        "reopen": approve_reopen,
    }

    def authorize(candidate, phase, cutoff):
        check = approvals.get(phase)
        return (
            candidate == work and check is not None
            and check(originals_root, derived_root, candidate, cutoff) is True
        )

    receipt = prepare_page(
        work, png, attempt_root=attempt_root, derived_root=derived_root,
        request_id=request_id, config=config, transport=transport,
        budget=budget, authorize=authorize, end=end,
    )
    return revision, work, receipt


def retain_for_review(root, work, observation):
    # The supervisor has approved retention of this exact work and observation.
    with Store(root) as store:
        return publish_observation(store, work, observation)


def inspect_for_review(root, manifest_id, work, *, check_current, end):
    key = page_work_key(work)

    def authorize(current, cutoff):
        return check_current(manifest_id, key, current, cutoff) is True

    return read_observation(root, manifest_id, work, authorize=authorize, end=end)


def project_after_review(
    root, manifest_id, work, *, revision, review, check_current, review_approves, end,
):
    # Supply the independently approved review after comparing the exact page and lines.
    from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks

    key = page_work_key(work)

    def authorize(current, cutoff):
        return (
            check_current(manifest_id, key, current, cutoff) is True
            and review_approves(review, manifest_id, key, revision, "visual-blocks", cutoff)
            is True
        )

    return read_reviewed_page_blocks(
        root, manifest_id, work, revision=revision, authorize=authorize, end=end,
    )
```

When using the low-level helpers manually, use the work key to serialize
dispatch externally. The store keeps immutable
manifests and has no current-record alias, dispatch lock or replay mechanism.
Reopen an approved retained result before considering a new observation.
Keep provider attempts with unknown completion unresolved until an operator
reconciles them. A refused or interrupted observation may already have incurred
usage. Preserve available usage, including zero, and retain missing counts as
unknown. Reconcile ambiguous store publication before retrying and apply the
operator's retention policy to the manifest and original. Changed source or
producer pins require a new work key and review. Permission withdrawal prevents
reuse even when all stored pins still match.

Retain only with explicit approval. Pass the receipt's manifest ID and the
same work to `inspect_for_review`, or use the manually retained manifest ID.
Keep that ID as a trusted locator and check current authority on each reopen. Inspect the literal lines
and unreadable markers privately against the original. Establish an independent
review record before calling the projection function. Start each reopen or
projection with its own finite absolute monotonic end, at most 30 seconds ahead.
Projection uses a single authorized observation read and checks authority again
after validating the new provenance records. The locator and a matching work key
carry no approval by themselves.

Projection returns a dependency and visual transcription blocks in literal line
order, with anchors such as `page:2:line:1` and no inferred geometry or crop.
It preserves the unreadable markers and records uncertainty. An empty unreadable
observation can remain private in the store and yields no usable projection.
Keep the blocks separate from verified native text. The
[native ingestion and retrieval paths](../ingestion.md#supported-formats-and-bounded-subset)
retain their existing admission rules. Projection does not publish to those paths,
activate an index, enable serving or release images or text. Any downstream
chunking or use requires its own compatible contract, verified provenance and
current authorization.

[Work record](../../src/slaif_raggedized_helper/private_page_observation_record.py)
· [Private retention and reopen](../../src/slaif_raggedized_helper/private_page_observation_store.py)
· [Provenance records](../../src/slaif_raggedized_helper/provenance_records.py)

## Office import profile

The Office import profile requires system-wide LibreOffice Writer for DOCX,
Impress for PPTX, Calc for XLSX, and Poppler for PDF inspection and
rasterization. Native text-only setup can omit these packages. The profile
defines system prerequisites for qualification of private offline conversion.

On Debian or Ubuntu, use the [Office package list](../../config/office-system-requirements.txt)
from the repository root. In an approved maintenance window, confirm the
candidate versions and origins against the deployment's approved builds and
APT sources. After approval, the operator can provision those packages with
the following commands.

```bash
mapfile -t packages < config/office-system-requirements.txt &&
  apt-cache policy "${packages[@]}"
# After reviewing candidates and origins, in the same Bash session:
sudo apt-get install "${packages[@]}"
```

Check the installed state and exact versions, including LibreOffice core,
and record the resolved executables and their reported versions.

```bash
(
  set -e
  mapfile -t packages < config/office-system-requirements.txt
  for package in "${packages[@]}" libreoffice-core; do
    status=$(dpkg-query -W -f='${Status}' "$package")
    test "$status" = 'install ok installed' || exit 1
    dpkg-query -W -f='${Package}\t${Version}\n' "$package"
  done
  command -v soffice pdfinfo pdftotext pdftoppm
  soffice --version
  pdfinfo -v
  pdftotext -v
  pdftoppm -v
)
```

Compare the recorded versions with the approved builds for this host and
confirm that Writer, Impress, Calc and core are from the same LibreOffice
build. A failed check, missing component or unapproved build fails profile
qualification. A passing LibreOffice version probe alone leaves XLSX support
unverified.

In the isolated workspace described above, prepare three small read-only
synthetic inputs with known content and expected page counts. The DOCX check
uses a paragraph with a unique marker. The PPTX check uses distinct markers
on two slides. The XLSX check uses distinct markers on two sheets with known
print layouts. Run each conversion separately with a fresh private profile
and output directory. With the workspace's resource limits in place, the
following Bash example checks one fixture per invocation. Set `fixture` to
its absolute path and `extension` to `docx`, `pptx`, or `xlsx`.

```bash
(
  set -e
  umask 077
  scratch=$(mktemp -d /tmp/office-smoke.XXXXXXXX)
  trap 'rm -rf -- "$scratch"' EXIT
  mkdir "$scratch/out"
  timeout 30s soffice "-env:UserInstallation=file://$scratch/profile" \
    --headless --convert-to pdf --outdir "$scratch/out" "$fixture"
  name=${fixture##*/}
  pdf="$scratch/out/${name%."$extension"}.pdf"
  test -s "$pdf"
  pdfinfo "$pdf"
  pdftotext -layout "$pdf" -
  pdftoppm -f 1 -l 1 -singlefile -png "$pdf" "$scratch/page"
  test -s "$scratch/page.png"
)
```

The check passes only when the PDF opens, its page count and marker placement
match the fixture, and Poppler renders a page. An absent, empty, unreadable
or incorrect PDF fails qualification even if LibreOffice exits successfully.
The temporary profile, converted PDF and raster are removed when the check
exits. Retain the approved version record and check outcomes, and remove
disposable fixtures after verification.

### Convert approved Office bytes for private inspection

The optional private offline helper `convert_office_bytes` in
`slaif_raggedized_helper.private_office_process` produces one provisional PDF
for inspection. Use the example with a reviewed build that includes the helper.
Before calling it, independently verify the original OOXML package and
document type, retain the exact approved source bytes, and confirm current
source-access and conversion permission for this purpose. Supply exact
immutable bytes within the 2,000,000-byte limit and the matching lowercase
extension `docx`, `pptx`, or `xlsx`. The ZIP local-file header check covers
the input envelope. Format verification remains part of operator approval.

Qualify the fixed Linux runtime for each format. In addition to the Office
components above, the profile uses `/usr/bin/prlimit` and `/usr/bin/bwrap` with
user and PID namespaces, the installed `dash` and `cat`, and the approved
LibreOffice libraries, configuration, file filters, loader and fonts in the
fixed read-only mounts. Verify the complete installed runtime independently
and keep it stable during conversion. Supply the preapproved bare lowercase
SHA-256 digests of the exact source bytes and the fixed executable files
`/usr/lib/libreoffice/program/oosplash` and
`/usr/lib/libreoffice/program/soffice.bin`. Record the approved package build,
runtime and filter identity alongside those pins. The two executable hashes
cover those files. Runtime qualification covers their dependencies.

The helper selects the fixed import filter for the approved extension.
Writer uses `Office Open XML Text`, Impress uses `Impress MS PowerPoint 2007 XML`,
and Calc uses `Calc Office Open XML`. It uses one copied read-only input and a
fresh private LibreOffice profile and a 64 MiB sandbox tmpfs. The sandbox clears the inherited
environment, isolates networking and processes, drops capabilities, and
applies fixed limits of 30 CPU seconds, 6 GiB address space, 2,000,000 bytes
per output file, zero core dump bytes and 256 open file descriptors. Output
is collected in a capped anonymous regular file. The caller receives
bytes after cleanup, with converter diagnostics kept private. The absolute
monotonic end governs the entire call, including cleanup, and must be a finite
float at most 30 seconds ahead.

#### Convert one reviewed file with the installed command

Use a build with `raggedized office convert` and the qualified Linux tools
and format-specific LibreOffice components above. The command accepts a
nonempty regular input file up to 2,000,000 bytes and a reviewed lowercase
format of `docx`, `pptx`, or `xlsx`. Confirm the input type and purpose,
current source access and conversion rights, the installed runtime, and
stable private directories before supplying `--approved`. Keep the source
and output directories under operator control throughout the run.

Set `OFFICE_SOURCE` to the reviewed original's absolute path and
`OFFICE_FORMAT` to its reviewed format. Set `OFFICE_SOURCE_SHA256`,
`OFFICE_LAUNCHER_SHA256`, and `OFFICE_BINARY_SHA256` to the independently
approved bare lowercase SHA-256 digests described above. Set `OFFICE_PDF`
to a new PDF path in an existing stable private directory.

```bash
raggedized office convert \
  --input "${OFFICE_SOURCE:?set the reviewed original path}" \
  --format "${OFFICE_FORMAT:?set the reviewed format}" \
  --source-sha256 "${OFFICE_SOURCE_SHA256:?set the approved source pin}" \
  --launcher-sha256 "${OFFICE_LAUNCHER_SHA256:?set the approved launcher pin}" \
  --binary-sha256 "${OFFICE_BINARY_SHA256:?set the approved binary pin}" \
  --output "${OFFICE_PDF:?set a new PDF path}" \
  --approved
```

The command stages the complete PDF in the destination directory and
publishes the new name atomically without replacing an existing entry.
On exit zero, standard output contains a JSON object with `status` set to
`provisional`, the `format`, `source_sha256`, `pdf_sha256`, `pdf_bytes`,
`launcher_sha256`, and `binary_sha256`. Keep it with the original and
derivative identity record described below. An ordinary failure exits
with status 1 and a fixed diagnostic. A failure after publication, such as
deadline expiry or a receipt write failure, can leave the complete PDF
at the destination without a successful receipt. Check the destination
after a failed run and keep any PDF provisional pending review. Use a
fresh destination for a retry.

Review the PDF against the original before any downstream use. In
particular, check sheet print areas and page breaks as well as slide order,
pagination, and placement. Keep the original and derivative identities
distinct. After separate approval, import the reviewed derivative through
the [PDF ingestion path](../ingestion.md#supported-formats-and-bounded-subset).
Conversion and the receipt confer no access or indexing approval, and
the Office original remains outside native serving.

#### Call the Python helper

```python
from time import monotonic

from slaif_raggedized_helper.private_office_process import convert_office_bytes


def prepare_pdf_for_review(
    approved_bytes: bytes,
    approved_extension: str,
    *,
    approved_source_sha256: str,
    approved_launcher_sha256: str,
    approved_binary_sha256: str,
) -> bytes:
    """Return a provisional PDF using an operator-approved source and runtime."""
    return convert_office_bytes(
        approved_bytes,
        approved_extension,
        original_sha256=approved_source_sha256,
        launcher_sha256=approved_launcher_sha256,
        binary_sha256=approved_binary_sha256,
        end=monotonic() + 15.0,
    )
```

A fixed `ValueError` reports ordinary refusal, including a pin mismatch,
unsupported input, failed isolation or conversion, deadline expiry, invalid or
oversized output, or incomplete cleanup. Refusal leaves no candidate for
inspection. The helper requires bounded output with a PDF header and terminal
`%%EOF`. Independently open and inspect the candidate in a qualified PDF
environment to verify its structure and compare it with the original. Check
page order and pagination, slide and image placement, font substitution,
clipped cells, print areas and hidden sheets. Record omissions and unresolved
differences. A successful process and valid PDF structure alone establish
neither fidelity nor release approval.

Keep a separate operator-controlled record associating the original format,
revision or archival identity and byte digest with the derivative PDF digest,
approved producer and settings, review outcome, and actual mapping from
original pages, slides or sheets and ranges to derivative PDF pages. Preserve
both identities even where a mapping is incomplete. Any later admission
requires explicit approval of the derivative's own access and retention
scope through the [PDF ingestion path](../ingestion.md#supported-formats-and-bounded-subset).
It creates its own PDF revision with PDF page locators. The association
supports review of the derivative and carries no native OOXML citation or
release authority.
