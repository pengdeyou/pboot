"""Template rendering.

Pboot provides Starlette's :class:`~starlette.templating.Jinja2Templates`
as well as the Flask-style ``render_template`` helpers, which use the
application's Jinja environment.
"""

from __future__ import annotations

import typing as t

from jinja2 import BaseLoader, Template, TemplateNotFound
from jinja2 import Environment as BaseEnvironment
from starlette.templating import Jinja2Templates as Jinja2Templates  # noqa

from ..globals import current_app
from ..helpers import stream_with_context as stream_with_context
from ..signals import before_render_template, template_rendered

if t.TYPE_CHECKING:  # pragma: no cover
    from ..app import Pboot


class Environment(BaseEnvironment):
    """Works like a regular Jinja environment, but knows about the
    application's blueprint template folders.
    """

    def __init__(self, app: Pboot, **options: t.Any) -> None:
        if "loader" not in options:
            options["loader"] = app.create_global_jinja_loader()
        BaseEnvironment.__init__(self, **options)
        self.app = app


class DispatchingJinjaLoader(BaseLoader):
    """A loader that looks for templates in the application and all the
    blueprint folders.
    """

    def __init__(self, app: Pboot) -> None:
        self.app = app

    def get_source(
        self, environment: BaseEnvironment, template: str
    ) -> tuple[str, str | None, t.Callable[[], bool] | None]:
        if self.app.config.get("EXPLAIN_TEMPLATE_LOADING"):
            return self._get_source_explained(environment, template)

        return self._get_source_fast(environment, template)

    def _get_source_fast(
        self, environment: BaseEnvironment, template: str
    ) -> tuple[str, str | None, t.Callable[[], bool] | None]:
        for _srcobj, loader in self._iter_loaders(template):
            try:
                return loader.get_source(environment, template)
            except TemplateNotFound:
                continue
        raise TemplateNotFound(template)

    def _get_source_explained(
        self, environment: BaseEnvironment, template: str
    ) -> tuple[str, str | None, t.Callable[[], bool] | None]:
        from ..debughelpers import explain_template_loading_attempts

        attempts: list[t.Any] = []
        found: tuple[str, str | None, t.Callable[[], bool] | None] | None = None

        for srcobj, loader in self._iter_loaders(template):
            try:
                rv = loader.get_source(environment, template)
            except TemplateNotFound:
                rv = None

            attempts.append((srcobj, loader, rv))

            if found is None and rv is not None:
                found = rv

        explain_template_loading_attempts(self.app, template, attempts)

        if found is not None:
            return found

        raise TemplateNotFound(template)

    def _iter_loaders(self, template: str) -> t.Iterator[tuple[t.Any, BaseLoader]]:
        loader = self.app.jinja_loader
        if loader is not None:
            yield self.app, loader

        for blueprint in self.app.iter_blueprints():
            loader = blueprint.jinja_loader
            if loader is not None:
                yield blueprint, loader

    def list_templates(self) -> list[str]:
        result = set()
        loader = self.app.jinja_loader
        if loader is not None:
            result.update(loader.list_templates())

        for blueprint in self.app.iter_blueprints():
            loader = blueprint.jinja_loader
            if loader is not None:
                for template in loader.list_templates():
                    result.add(template)

        return list(result)


def render_template(template_name: str, **context: t.Any) -> str:
    """Render a template by name with the given context.

    :param template_name: The name of the template to render.
    :param context: The variables to make available in the template.
    """
    app = current_app
    template = app.jinja_env.get_template(template_name)
    ctx = app.update_template_context(context)
    before_render_template.send(app, template=template, context=ctx)
    rv = template.render(ctx)
    template_rendered.send(app, template=template, context=ctx)
    return rv


def render_template_string(source: str, **context: t.Any) -> str:
    """Render a template from a string with the given context."""
    app = current_app
    template = app.jinja_env.from_string(source)
    ctx = app.update_template_context(context)
    before_render_template.send(app, template=template, context=ctx)
    rv = template.render(ctx)
    template_rendered.send(app, template=template, context=ctx)
    return rv


async def stream_template(
    template_name: str, **context: t.Any
) -> t.AsyncGenerator[str, None]:
    """Render a template by name and stream the result."""
    app = current_app
    template = app.jinja_env.get_template(template_name)
    ctx = app.update_template_context(context)
    yield template.render(ctx)


async def stream_template_string(
    source: str, **context: t.Any
) -> t.AsyncGenerator[str, None]:
    """Render a template from a string and stream the result."""
    app = current_app
    template = app.jinja_env.from_string(source)
    ctx = app.update_template_context(context)
    yield template.render(ctx)


__all__ = [
    "DispatchingJinjaLoader",
    "Template",
    "Environment",
    "Jinja2Templates",
    "render_template",
    "render_template_string",
    "stream_template",
    "stream_template_string",
]
