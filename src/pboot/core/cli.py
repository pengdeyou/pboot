"""The ``pboot`` command line interface."""

from __future__ import annotations

import importlib
import os
import sys
import typing as t
from functools import update_wrapper

import click

if t.TYPE_CHECKING:  # pragma: no cover
    from .app import Pboot


class NoAppException(click.UsageError):
    """Raised when no application could be found."""


def find_best_app(module: t.Any) -> Pboot:
    """Find the best application in the given module.

    The module must have a variable named ``app`` or ``application``.
    """
    from .app import Pboot

    candidates: list[t.Any] = []

    for name in ("app", "application"):
        candidate = getattr(module, name, None)
        if candidate is None:
            continue
        if isinstance(candidate, Pboot):
            return candidate
        if isinstance(candidate, type) and issubclass(candidate, Pboot):
            return candidate()
        candidates.append(candidate)

    for candidate in candidates:
        if callable(candidate):
            try:
                app = candidate()
            except TypeError:  # pragma: no cover
                continue
            if isinstance(app, Pboot):
                return app

    for name in dir(module):
        candidate = getattr(module, name)
        if isinstance(candidate, Pboot):
            return candidate

    raise NoAppException(
        "Failed to find a Pboot application in the given module. Use"
        " 'Pboot(__name__)' or name the application 'app'."
    )


def prepare_import(path: str) -> str:
    """Prepare an import string for the app."""
    path = path.replace("\\", "/")

    if path.startswith("."):
        raise NoAppException(
            "The app path must not start with a '.', it must be an import"
            " path such as 'myapp.app:app'."
        )

    if ":" in path:
        module, _, attr = path.partition(":")
        if not module or not attr:
            raise NoAppException(
                "The app path must be in the form 'module:attribute' or 'module'."
            )
        return f"{module}:{attr}"

    return path


def ensure_cwd_importable() -> None:
    """Make the current working directory importable.

    Console scripts do not add the working directory to ``sys.path``,
    so ``pboot --app app run`` would not find ``app.py`` in the current
    directory. Flask does the same, and the expectation is the same.
    """
    cwd = os.getcwd()

    if cwd not in sys.path:
        sys.path.insert(0, cwd)


def find_app_attribute(module: t.Any) -> str:
    """Find the name of the application attribute in the given module."""
    from .app import Pboot

    for name in ("app", "application"):
        candidate = getattr(module, name, None)

        if isinstance(candidate, Pboot):
            return name

    for name in dir(module):
        candidate = getattr(module, name, None)

        if isinstance(candidate, Pboot):
            return name

    raise NoAppException(
        "Failed to find a Pboot application in the given module. Use"
        " 'Pboot(__name__)' or name the application 'app'."
    )


def resolve_import_string(import_string: str) -> tuple[str, bool]:
    """Normalize an import string to the ``module:attribute`` form.

    :return: The import string and whether the attribute is a factory.
    """
    from .app import Pboot

    ensure_cwd_importable()

    module_name, _, attr_name = import_string.partition(":")

    if attr_name:
        module = importlib.import_module(module_name)
        candidate = getattr(module, attr_name, None)
        is_factory = not isinstance(candidate, Pboot) and callable(candidate)
        return import_string, is_factory

    module = importlib.import_module(module_name)
    attr_name = find_app_attribute(module)
    return f"{module_name}:{attr_name}", False


def load_app(import_string: str) -> Pboot:
    """Load the application from the given import string."""
    ensure_cwd_importable()

    import_string = prepare_import(import_string)

    module_name, _, attr_name = import_string.partition(":")

    try:
        module = importlib.import_module(module_name)
    except ImportError as e:
        raise NoAppException(f"Could not import {module_name!r}: {e}") from None

    if attr_name:
        try:
            app = getattr(module, attr_name)
        except AttributeError:
            raise NoAppException(
                f"Failed to find attribute {attr_name!r} in {module_name!r}."
            ) from None

        if isinstance(app, type):
            app = app()

        if not hasattr(app, "router"):
            raise NoAppException(
                f"{import_string!r} does not look like a Pboot application."
            )

        return t.cast("Pboot", app)

    return find_best_app(module)


def _load_app(ctx: click.Context) -> Pboot:
    """Load the application for the given context."""
    root = ctx.find_root()
    group = root.command

    if not isinstance(group, PbootGroup):  # pragma: no cover
        raise NoAppException("Could not locate the Pboot command group.")

    return group.load_app(root)


def locate_app(module: t.Any) -> Pboot | None:
    """Find the application in the given module."""
    from .app import Pboot

    for name in ("app", "application"):
        candidate = getattr(module, name, None)

        if isinstance(candidate, Pboot):
            return candidate

        if isinstance(candidate, type) and issubclass(candidate, Pboot):
            return candidate()

    return None


def find_app_by_string(module: t.Any, app_name: str) -> Pboot | None:
    """Find the application in the module by the given name."""
    from .app import Pboot

    candidate = getattr(module, app_name, None)

    if isinstance(candidate, Pboot):
        return candidate

    if isinstance(candidate, type) and issubclass(candidate, Pboot):
        return candidate()

    return None


def load_dotenv(
    path: str | os.PathLike[str] | None = None,
    stream: t.IO[str] | None = None,
) -> bool:
    """Load the ``.env`` file, if python-dotenv is installed.

    :return: ``True`` when the file was loaded.
    """
    try:
        from dotenv import load_dotenv as _load_dotenv
    except ImportError:
        return False

    return bool(_load_dotenv(path, stream=stream))


def show_server_banner(debug: bool, app_import_path: str | None) -> None:
    """Show the banner that is printed when the server starts."""
    if app_import_path is not None:
        message = f" * Serving Flask app {app_import_path!r}"
    else:
        message = " * Serving Pboot app"

    if debug:
        message += " (debug mode)"

    click.echo(message)


class ScriptInfo:
    """Holds the information about the application a command runs against."""

    def __init__(
        self,
        app_import_path: str | None = None,
        app: Pboot | None = None,
        set_debug_flag: bool = True,
    ) -> None:
        self.app_import_path = app_import_path
        self.app = app
        self.set_debug_flag = set_debug_flag
        self._loaded_app: Pboot | None = None

    def load_app(self) -> Pboot | None:
        """Load the application."""
        if self._loaded_app is not None:
            return self._loaded_app

        if self.app is not None:
            self._loaded_app = self.app
        elif self.app_import_path:
            self._loaded_app = load_app(self.app_import_path)

        return self._loaded_app

    def load_dotenv(self) -> bool:
        """Load the ``.env`` file."""
        from .helpers import get_load_dotenv

        if not get_load_dotenv():
            return False

        return load_dotenv()


def with_appcontext(f: t.Any) -> t.Any:
    """Decorate a command to run with an application context pushed."""

    @click.decorators.pass_context
    def decorator(ctx: click.Context, /, *args: t.Any, **kwargs: t.Any) -> t.Any:
        root = ctx.find_root()
        app = None

        if ctx.obj and isinstance(ctx.obj, dict):
            app = ctx.obj.get("app")

        if app is None:
            group = root.command

            if isinstance(group, PbootGroup):
                app = group.load_app(root)

        if app is None:
            raise NoAppException(
                "Could not locate a Pboot application. Use the '--app'"
                " option, or set the PBOOT_APP environment variable."
            )

        with app.app_context():
            return ctx.invoke(f, *args, **kwargs)

    return update_wrapper(decorator, f)


class AppGroup(click.Group):
    """A group of commands that belong to an application.

    Extensions can register their own commands with the
    ``@app.cli.command()`` decorator.
    """

    def command(self, *args: t.Any, **kwargs: t.Any) -> t.Any:
        """Register a command, with the application context pushed."""
        with_context = kwargs.pop("with_appcontext", True)

        def decorator(f: t.Any) -> t.Any:
            if with_context:
                f = with_appcontext(f)

            cmd = click.decorators.command(*args, **kwargs)(f)
            self.add_command(cmd)
            return cmd

        return decorator

    def group(self, *args: t.Any, **kwargs: t.Any) -> t.Any:
        """Register a group of commands."""

        def decorator(f: t.Any) -> t.Any:
            cmd = click.decorators.group(*args, **kwargs)(f)
            self.add_command(cmd)
            return cmd

        return decorator


class PbootGroup(click.Group):
    """The ``pboot`` command group."""

    def __init__(self, *args: t.Any, **kwargs: t.Any) -> None:
        super().__init__(*args, **kwargs)
        self.app: Pboot | None = None
        self._app_import_name: str | None = None

    def _import_name(self, ctx: click.Context) -> str | None:
        """Find the import name of the application to load."""
        if ctx.obj and isinstance(ctx.obj, dict):
            name = ctx.obj.get("import_name")
            if name:
                return t.cast("str", name)

        name = ctx.params.get("import_name") if ctx.params else None
        if name:
            return t.cast("str", name)

        return os.environ.get("PBOOT_APP")

    def load_app(self, ctx: click.Context) -> Pboot:
        import_name = self._import_name(ctx)

        if self.app is not None and self._app_import_name == import_name:
            return self.app

        if not import_name:
            raise NoAppException(
                "Could not locate a Pboot application. Use the '--app'"
                " option, or set the PBOOT_APP environment variable."
            )

        self.app = load_app(import_name)
        self._app_import_name = import_name
        self._load_app_commands(self.app)
        return self.app

    def get_command(self, ctx: click.Context, name: str) -> click.Command | None:
        """Find a command, including the ones registered on the app."""
        rv = super().get_command(ctx, name)

        if rv is not None:
            return rv

        try:
            app = self.load_app(ctx)
        except Exception:
            return None

        app_cli = getattr(app, "cli", None)

        if app_cli is None:  # pragma: no cover
            return None

        return t.cast("click.Command | None", app_cli.get_command(ctx, name))

    def list_commands(self, ctx: click.Context) -> list[str]:
        """List the commands, including the ones registered on the app."""
        names = list(super().list_commands(ctx))

        try:
            app = self.load_app(ctx)
        except Exception:
            return names

        app_cli = getattr(app, "cli", None)

        if app_cli is not None:
            for name in app_cli.commands:
                if name not in names:
                    names.append(name)

        return names

    def _load_app_commands(self, app: Pboot) -> None:
        """Add the commands registered on the application to this group."""
        app_cli = getattr(app, "cli", None)

        if app_cli is None:  # pragma: no cover
            return

        for name, cmd in app_cli.commands.items():
            if name not in self.commands:
                self.add_command(cmd, name)


def get_version() -> str:
    """Return the version of Pboot."""
    from pboot.core._internal.version import __version__

    return __version__


def version_option() -> t.Callable[[t.Callable[..., t.Any]], t.Callable[..., t.Any]]:
    """A click option that shows the version and exits."""
    option: t.Callable[[t.Callable[..., t.Any]], t.Callable[..., t.Any]] = (
        click.version_option(version=get_version(), prog_name="pboot")
    )
    return option


def _use_utf8_output() -> None:
    """Make the console output UTF-8.

    Windows consoles default to a legacy code page, which makes printing
    non-ASCII text fail. Errors are replaced instead of raising.
    """
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)

        if reconfigure is None:  # pragma: no cover
            continue

        try:
            reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # pragma: no cover
            pass


@click.group(
    cls=PbootGroup,
    context_settings={"help_option_names": ["-h", "--help"]},
    invoke_without_command=False,
)
@click.option(
    "--app",
    "import_name",
    envvar="PBOOT_APP",
    default=None,
    help="The application to load, in the form 'module:attribute'.",
)
@click.option(
    "--debug/--no-debug",
    default=None,
    envvar="PBOOT_DEBUG",
    help="Run with debug mode.",
)
@version_option()
@click.pass_context
def main(ctx: click.Context, import_name: str | None, debug: bool | None) -> None:
    """The Pboot command line interface."""
    _use_utf8_output()
    ctx.ensure_object(dict)
    ctx.obj["import_name"] = import_name
    ctx.obj["debug"] = debug


@main.command("run", short_help="Run the development server.")
@click.option("--host", default="127.0.0.1", help="The interface to bind to.")
@click.option("--port", default=8000, type=int, help="The port to bind to.")
@click.option("--reload", is_flag=True, help="Reload on code changes.")
@click.option("--workers", default=None, type=int, help="Number of worker processes.")
@click.option(
    "--root-path",
    default="",
    help="The ASGI root path the application is served from.",
)
@click.pass_context
def run_command(
    ctx: click.Context,
    host: str,
    port: int,
    reload: bool,
    workers: int | None,
    root_path: str,
) -> None:
    """Run the application with an ASGI server."""
    try:
        import uvicorn
    except ImportError:  # pragma: no cover
        raise click.ClickException(
            'The "uvicorn" package is required. Install it with'
            ' "pip install pboot[standard]".'
        ) from None

    app = _load_app(ctx)
    ctx.obj["app"] = app

    if root_path:
        app.root_path = root_path

    if ctx.obj.get("debug"):
        app.debug = True

    click.echo(f" * Running on http://{host}:{port}{root_path}")

    if reload:
        import_string = ctx.obj.get("import_name")

        if not import_string:
            raise click.ClickException(
                "Reloading requires the application to be importable by name."
            )

        # uvicorn 的重载模式需要 "module:attribute" 形式的导入字符串,
        # 工厂函数还需要 factory=True。
        try:
            import_string, is_factory = resolve_import_string(import_string)
        except NoAppException as e:
            raise click.ClickException(str(e)) from None

        uvicorn.run(
            import_string,
            host=host,
            port=port,
            reload=True,
            workers=workers,
            factory=is_factory,
        )
    else:
        uvicorn.run(app, host=host, port=port, workers=workers)


@main.command("routes", short_help="Show the registered routes.")
@click.option(
    "--sort",
    "-s",
    type=click.Choice(["endpoint", "methods", "rule"]),
    default="endpoint",
)
@click.option("--all-methods", "-a", is_flag=True, help="Show every HTTP method.")
@click.pass_context
def routes_command(ctx: click.Context, sort: str, all_methods: bool) -> None:
    """Show the registered routes."""
    app = _load_app(ctx)
    rows: list[tuple[str, str, str]] = []

    from .routing import iter_route_contexts

    for context in iter_route_contexts(app.router.routes):
        route = context.original_route
        path = context.path
        methods = sorted(getattr(route, "methods", None) or [])
        name = context.name or ""

        if not path:
            continue

        if not all_methods:
            shown = [m for m in methods if m not in {"HEAD", "OPTIONS"}] or methods
        else:
            shown = methods

        for method in shown:
            rows.append((method, path, name))

    if sort == "methods":
        rows.sort(key=lambda row: (row[0], row[1]))
    elif sort == "rule":
        rows.sort(key=lambda row: (row[1], row[0]))
    else:
        rows.sort(key=lambda row: (row[2], row[1]))

    widths = [max((len(row[i]) for row in rows), default=0) for i in range(3)]

    for method, path, name in rows:
        click.echo(f"{method:<{widths[0]}}  {path:<{widths[1]}}  {name:<{widths[2]}}")


@main.command("shell", short_help="Run a shell in the application context.")
@click.pass_context
def shell_command(ctx: click.Context) -> None:
    """Start an interactive shell with the application context pushed."""
    import code

    app = _load_app(ctx)

    with app.app_context():
        context = app.make_shell_context()
        banner = (
            f"Python {sys.version} on {sys.platform}\n"
            f"App: {app.name}\n"
            f"App path: {app.app_root_path}\n"
        )
        code.interact(banner=banner, local=context)


#: The entry point of the ``pboot`` command.
cli = main


if __name__ == "__main__":  # pragma: no cover
    main()


__all__ = [
    "AppGroup",
    "NoAppException",
    "PbootGroup",
    "ScriptInfo",
    "cli",
    "find_app_by_string",
    "find_best_app",
    "load_app",
    "load_dotenv",
    "locate_app",
    "main",
    "find_app_attribute",
    "get_version",
    "prepare_import",
    "resolve_import_string",
    "show_server_banner",
    "version_option",
    "with_appcontext",
]
