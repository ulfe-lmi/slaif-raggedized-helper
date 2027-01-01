# External tool requirements

Ordinary native text ingestion needs neither tool below. These are proposed,
optional system tools for the application as a whole. Each would be a prerequisite
for its corresponding feature if enabled and qualified.

| Proposed feature | System package | Executable and purpose | Read-only version probe |
| --- | --- | --- | --- |
| PDF page rasterization | Poppler (`poppler-utils`) | `pdftoppm -f N -l N -singlefile -png INPUT OUTPUT_PREFIX` renders one page to PNG. Use a validated positive page number for `N`, an approved input and a private output prefix. | `pdftoppm -v` |
| Office-to-PDF conversion | LibreOffice (Debian/Ubuntu examples: `libreoffice-writer`, `libreoffice-impress`, `libreoffice-calc`) | `soffice --headless` converts DOCX, PPTX and XLSX to PDF. | `soffice --version` |

This inventory describes proposed adapters. See the [ingestion guide](../ingestion.md)
for implemented input paths, including native PDF text extraction.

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

## Office import profile

The Office import profile requires system-wide LibreOffice Writer for DOCX,
Impress for PPTX, Calc for XLSX, and Poppler for PDF inspection and
rasterization. Native text-only setup can omit these packages. The profile
defines system prerequisites for qualification of the proposed adapters.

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
