# Quickstart

Start with two local checks, then try the optional citation demo. You need
a checkout, Python 3.12+ and `uv`. Run commands from the repository root.
The first sync may download packages. The checks need no model, GPU,
Gateway access or private documents.

## 1. Inspect the available commands

```sh
uv sync --locked
uv run raggedized --help
uv run raggedized qualification gates
```

Look for the command list and a JSON object with a `gates` field.
Entries such as `DIRECT-01` describe prerequisites. A status of `NOT_RUN`
means there is no measurement from this check.

## 2. Diagnose the example configuration

```sh
uv run raggedized doctor --config config/examples/example-config.json
```

**Expect exit 1.** The [example](config/examples/example-config.json) is
valid configuration with intentionally unqualified model manifests. In the
JSON, look for `"config": "valid"` and `MODEL_UNQUALIFIED` issues. You may
also see `SECRET_ABSENT`. Leave the placeholders in place for this exercise.
The command inspects local prerequisites without contacting a model.

If the command is missing, check the [installation steps](INSTALL.md).
For exit 2, check the arguments against `uv run raggedized doctor --help`.

## 3. Follow an answer back to its source

The optional [text and native PDF demo](docs/parallel/text-demo.md) needs
the [test backends](INSTALL.md#development-test-backends) in addition to
the package. With those ready, run the text case.

```sh
PYTHONPATH=src:tests/unit:tests/integration uv run python -m pytest -s tests/integration/test_private_online_serving_text_demo.py
```

If collection reports a missing `SLAIF_CPU_V2_TEST_PACKAGES` variable,
prepare the CPU-v2 fixture and export its paths in the same shell first.

The test asks “What word appears on the second line of Data Titre?”
The scripted answer is “The second line reads vrstica.” Compare the
answer with the literal excerpt fetched over HTTP using the citation.
The transcript includes the document version and confirms shutdown.

The test uses disposable data and a real loopback listener with a simulated
Gateway, encoder and reranker. For a page anchor and block offsets, continue
with the two-page PDF example in the same guide.

Next, explore the [API requests and outcomes](docs/api.md) or
[prepare your own approved sources](docs/ingestion-operator.md).
For a local synthetic example that measures files before import, see
[Prepare an approved source manifest](docs/parallel/source-cli-api.md#prepare-an-approved-source-manifest).
