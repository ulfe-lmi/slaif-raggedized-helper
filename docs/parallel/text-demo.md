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
