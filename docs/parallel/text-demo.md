# Synthetic text serving demo

From the repository root, use the prepared locked development environment
described in the [verification contract](../../TESTING.md#verification-contract).
The test uses the [native tokenizer, CPU-v2 and reranker test backends](../../.github/workflows/oap.yml)
from the development test setup.

```sh
python -m pytest -s tests/integration/test_private_online_serving_text_demo.py
```

The test submits one question to the checked product server over loopback,
then reads the cited excerpt over HTTP from the same listener. The Gateway
answer, encoder and reranker are simulated. The source is disposable fixture
text and the tokenizer runs locally.

The transcript shows the question, fixture answer, citation ID, document and
version, literal excerpt and confirmation that the serving process stopped.

## Synthetic native PDF serving demo

Use the same locked development environment and local test backends. The
isolated PDF extractor needs `PDF_TEST_RUNTIME` and `PDF_TEST_PACKAGES`.
The tokenizer needs `SLAIF_NATIVE_TEST_ROOT`, `SLAIF_NATIVE_TEST_PYTHON` and
`SLAIF_NATIVE_TEST_PACKAGES`. The worker fixtures need
`SLAIF_CPU_V2_TEST_ROOT`, `SLAIF_CPU_V2_TEST_PACKAGES`,
`SLAIF_GPU_TEST_ROOT` and `SLAIF_GPU_TEST_PACKAGES`. Follow the
[product test setup](../../.github/workflows/oap.yml) for these bindings.

Run both page examples from the repository root.

```sh
PYTHONPATH=src:tests/unit:tests/integration python -m pytest -s \
  tests/integration/test_private_online_serving_native_page.py::test_checked_native_pdf_search_answer_and_reopen \
  'tests/integration/test_private_online_serving_native_page.py::test_checked_native_pdf_second_page_answer_and_reopen[E2]'
```

The two-page fixture covers native PDF text. The local extractor and
tokenizer prepare the fixture. The loopback HTTP check reopens each cited
page from the original PDF revision. The Gateway replies are scripted, and
the encoder, reranker and answer token counters are simulated. Scanned pages,
OCR and image answers are outside this demo.

Each transcript shows the question, fixture answer, citation ID, page anchor,
half-open block offsets and literal reopened excerpt after the test checks
snapshot and revision continuity.
