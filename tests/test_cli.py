import os
import sys

import pytest
from click.testing import CliRunner

from pboot.cli import cli
from pboot.cli import find_best_app
from pboot.cli import load_app
from pboot.cli import prepare_import


@pytest.fixture
def cli_runner():
    return CliRunner()


@pytest.fixture
def app_module(tmp_dir, monkeypatch):
    """A module with an application, importable by name."""
    module_dir = tmp_dir / "apppkg"
    if not module_dir.exists():
        module_dir.mkdir()
    (module_dir / "__init__.py").write_text("")
    (module_dir / "main.py").write_text(
        "from pboot import Pboot\n\n"
        "app = Pboot(__name__)\n\n"
        "@app.route('/')\n"
        "async def index():\n"
        "    return 'index'\n"
    )
    monkeypatch.syspath_prepend(str(tmp_dir))
    return "apppkg.main"


def test_help(cli_runner):
    result = cli_runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "run" in result.output
    assert "routes" in result.output
    assert "shell" in result.output


def test_version_option_missing(cli_runner):
    result = cli_runner.invoke(cli, ["--version"])
    assert result.exit_code != 0


def test_prepare_import():
    assert prepare_import("apppkg.main") == "apppkg.main"
    assert prepare_import("apppkg.main:app") == "apppkg.main:app"

    with pytest.raises(Exception):
        prepare_import(".relative")


def test_load_app(app_module):
    app = load_app(f"{app_module}:app")
    assert app.name == app_module


def test_load_app_without_attribute(app_module):
    app = load_app(app_module)
    assert app.name == app_module


def test_load_app_unknown_module():
    with pytest.raises(Exception):
        load_app("does.not.exist:app")


def test_find_best_app(app_module):
    import importlib

    module = importlib.import_module(app_module)
    app = find_best_app(module)
    assert app.name == app_module


def test_routes_command(cli_runner, app_module):
    result = cli_runner.invoke(cli, ["--app", app_module, "routes"])
    assert result.exit_code == 0
    assert "/" in result.output
    assert "index" in result.output


def test_routes_command_without_app(cli_runner):
    result = cli_runner.invoke(cli, ["routes"])
    assert result.exit_code != 0
    assert "PBOOT_APP" in result.output or "app" in result.output.lower()


def test_app_env_var(cli_runner, app_module, monkeypatch):
    monkeypatch.setenv("PBOOT_APP", app_module)
    result = cli_runner.invoke(cli, ["routes"])
    assert result.exit_code == 0
    assert "index" in result.output


def test_test_cli_runner(app):
    runner = app.test_cli_runner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0


def test_routes_command_lists_included_router(app_module, cli_runner):
    result = cli_runner.invoke(cli, ["--app", app_module, "routes"])
    assert result.exit_code == 0
    assert "index" in result.output
