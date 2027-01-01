"""Preserve private serve routing alongside the Office CLI."""

import pytest

from slaif_raggedized_helper import cli, private_office_cli, private_online_serve_cli


@pytest.fixture
def serve_context():
    # The dispatch tests pass an opaque context through the entry boundary.
    return private_online_serve_cli.ServingLaunchContext(
        owner=object(),
        path="/synthetic/serve-plan.json",
        expected_sha256="a" * 64,
        startup_end=1.0,
        approval=object(),
        evidence=object(),
        gateway=object(),
    )


def test_office_with_serve_context_refuses_before_office_dispatch(
    serve_context, monkeypatch, capsys,
):
    def unexpected(*args, **kwargs):
        pytest.fail("the serve-only context reached Office dispatch")

    monkeypatch.setattr(private_office_cli, "main", unexpected)
    assert cli.main(["office", "convert", "--help"], serve_context=serve_context) == 2
    captured = capsys.readouterr()
    assert captured.out == '{"schema":1,"status":"refused","scope":"plan_run"}\n'
    assert captured.err == ""


def test_office_help_without_serve_context(capsys):
    with pytest.raises(SystemExit) as stopped:
        cli.main(["office", "convert", "--help"])
    assert stopped.value.code == 0
    captured = capsys.readouterr()
    assert "docx,pptx,xlsx" in captured.out
    assert "--source-sha256" in captured.out
    assert captured.err == ""


def test_serve_dispatch_passes_the_same_context_and_arguments(serve_context, monkeypatch):
    args = ["--run-plan", "--plan", serve_context.path, "--plan-sha256",
            serve_context.expected_sha256]
    calls = []

    def serve_main(tail, *, serve_context):
        calls.append((tail, serve_context))
        return 17

    monkeypatch.setattr(private_online_serve_cli, "main", serve_main)
    assert cli.main(["serve", *args], serve_context=serve_context) == 17
    (tail, received), = calls
    assert tail == args and received is serve_context
