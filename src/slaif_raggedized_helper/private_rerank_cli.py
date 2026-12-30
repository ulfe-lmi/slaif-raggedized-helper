"""Private command for checking reranker plan inputs offline."""

import sys
from time import monotonic

_USAGE = (
    "usage: python -m slaif_raggedized_helper.private_rerank_cli "
    "--check-plan --plan PATH --plan-sha256 HEX"
)


def _plan_options(args: list[str]) -> tuple[str, str] | None:
    if len(args) != 5:
        return None
    options = {}
    remaining = iter(args)
    for option in remaining:
        if option in options:
            return None
        if option == "--check-plan":
            options[option] = ""
        elif option in ("--plan", "--plan-sha256"):
            options[option] = next(remaining, "")
        else:
            return None

    path = options.get("--plan", "")
    digest = options.get("--plan-sha256", "")
    if (
        "--check-plan" not in options
        or not path.startswith("/")
        or len(digest) != 64
        or any(char not in "0123456789abcdef" for char in digest)
    ):
        return None
    return path, digest


def _inputs_checked(path: str, digest: str, end: float) -> bool:
    import warnings
    from concurrent.futures import CancelledError

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            from .private_rerank_plan import RerankPlanInspection, inspect_private_rerank_plan

            if not monotonic() < end:
                return False
            result = inspect_private_rerank_plan(path, plan_sha256=digest, end=end)
            return result is RerankPlanInspection.INPUTS_CHECKED and monotonic() < end
    except (CancelledError, InterruptedError):
        raise
    except Exception:
        return False


def main(args: list[str] | None = None) -> int:
    """Run the exact offline inspection command and print its fixed outcome."""
    end = monotonic() + 5.0
    args = sys.argv[1:] if args is None else args
    if args in (["-h"], ["--help"]):
        print(_USAGE)
        return 0
    options = _plan_options(args)
    if options is not None and monotonic() < end and _inputs_checked(*options, end):
        print('{"schema":1,"scope":"inputs_only","status":"inputs_checked"}')
        return 0
    print('{"schema":1,"scope":"inputs_only","status":"inputs_unavailable"}')
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
