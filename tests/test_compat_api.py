"""The compatibility surface that Pboot 3.x exposed."""

import pytest


def test_typing_module():
    from pboot import typing as ft

    for name in (
        "ResponseValue",
        "HeaderValue",
        "HeadersValue",
        "ResponseReturnValue",
        "ResponseClass",
        "AppOrBlueprintKey",
        "AfterRequestCallable",
        "BeforeRequestCallable",
        "ShellContextProcessorCallable",
        "TeardownCallable",
        "TemplateContextProcessorCallable",
        "TemplateFilterCallable",
        "TemplateGlobalCallable",
        "TemplateTestCallable",
        "URLDefaultCallable",
        "URLValuePreprocessorCallable",
        "ErrorHandlerCallable",
        "RouteCallable",
    ):
        assert hasattr(ft, name), name


def test_debughelpers_module():
    from pboot import debughelpers as dh

    assert issubclass(dh.UnexpectedUnicodeError, AssertionError)
    assert issubclass(dh.DebugFilesKeyError, KeyError)
    assert issubclass(dh.FormDataRoutingRedirect, AssertionError)
    assert callable(dh.explain_template_loading_attempts)


def test_sansio_aliases():
    from pboot.applications import Pboot
    from pboot.blueprints import Blueprint
    from pboot.sansio.app import App
    from pboot.sansio.blueprints import SansioBlueprint
    from pboot.sansio.scaffold import Scaffold

    assert App is Pboot
    assert SansioBlueprint is Blueprint
    assert Scaffold is Blueprint


def test_logging_alias():
    from pboot.logging import errors_stream
    from pboot.logging import wsgi_errors_stream

    assert wsgi_errors_stream() is not None
    assert errors_stream() is not None


def test_wrappers_base_aliases():
    from pboot.wrappers import Request
    from pboot.wrappers import RequestBase
    from pboot.wrappers import Response
    from pboot.wrappers import ResponseBase

    assert issubclass(Request, RequestBase)
    assert issubclass(Response, ResponseBase)


def test_cli_compat_names():
    from pboot import cli

    for name in (
        "AppGroup",
        "ScriptInfo",
        "with_appcontext",
        "locate_app",
        "find_app_by_string",
        "load_dotenv",
        "show_server_banner",
        "prepare_import",
        "load_app",
        "find_best_app",
    ):
        assert hasattr(cli, name), name


def test_app_has_cli_group(app):
    from pboot.cli import AppGroup

    assert isinstance(app.cli, AppGroup)
    assert app.cli.name == app.name


def test_app_cli_command_is_registered(app):
    @app.cli.command()
    def ping():
        """A custom command."""
        from pboot import current_app

        print(current_app.name)

    assert "ping" in app.cli.commands
    assert app.cli.commands["ping"].help == "A custom command."


def test_app_cli_command_runs_from_the_cli(tmp_dir, monkeypatch):
    from click.testing import CliRunner

    from pboot.cli import cli

    module_dir = tmp_dir / "clicmd"
    if not module_dir.exists():
        module_dir.mkdir()
    (module_dir / "__init__.py").write_text("")
    (module_dir / "main.py").write_text(
        "from pboot import Pboot\n\n"
        "app = Pboot(__name__)\n\n"
        "@app.cli.command()\n"
        "def ping():\n"
        "    \"\"\"A custom command.\"\"\"\n"
        "    from pboot import current_app\n"
        "    print('pong', current_app.name)\n"
    )
    monkeypatch.syspath_prepend(str(tmp_dir))

    runner = CliRunner()
    result = runner.invoke(cli, ["--app", "clicmd.main:app", "ping"])

    assert result.exit_code == 0, result.output
    assert "pong" in result.output

    help_result = runner.invoke(cli, ["--app", "clicmd.main:app", "--help"])
    assert "ping" in help_result.output


def test_script_info_loads_app(app):
    from pboot.cli import ScriptInfo

    info = ScriptInfo(app=app)
    assert info.load_app() is app


def test_locate_app(app):
    import types

    from pboot.cli import locate_app

    module = types.ModuleType("fake")
    module.app = app

    assert locate_app(module) is app
    assert locate_app(types.ModuleType("empty")) is None


def test_find_app_by_string(app):
    import types

    from pboot.cli import find_app_by_string

    module = types.ModuleType("fake")
    module.myapp = app

    assert find_app_by_string(module, "myapp") is app
    assert find_app_by_string(module, "other") is None


def test_with_appcontext_pushes_context(app):
    from pboot import current_app
    from pboot.cli import with_appcontext

    seen = {}

    @with_appcontext
    def command():
        seen["app"] = current_app._get_current_object()

    import click

    ctx = click.Context(click.Command("cmd"))
    ctx.obj = {"app": app}
    ctx.invoke(command)

    assert seen["app"] is app
