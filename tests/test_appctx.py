"""Application context behaviour."""

import pytest

from pboot_web import has_app_context
from pboot_web.core.globals import current_app, g


def test_app_context_push(app):
    with app.app_context():
        assert has_app_context()
        assert current_app._get_current_object() is app
    assert has_app_context() is False


def test_app_context_g(app):
    with app.app_context():
        g.value = 42
        assert g.value == 42
        assert "value" in g
        assert g.get("missing", "default") == "default"
        assert g.pop("value") == 42
        assert g.setdefault("other", 1) == 1


def test_app_context_teardown(app):
    calls = []

    @app.teardown_appcontext
    async def teardown(exc=None):
        calls.append(exc)

    with app.app_context():
        pass

    assert len(calls) == 1


def test_teardown_appcontext_runs_after_request(app, client):
    calls = []

    @app.teardown_appcontext
    async def teardown(exc=None):
        calls.append("teardown")

    @app.route("/")
    async def index():
        return "ok"

    client.get("/")
    assert calls == ["teardown"]


def test_current_app_outside_context_raises():
    with pytest.raises(RuntimeError):
        _ = current_app.name


def test_g_outside_context_raises():
    with pytest.raises(RuntimeError):
        _ = g.value


def test_app_context_copy(app):
    with app.app_context() as ctx:
        copy = ctx.copy()
        assert copy is not ctx
        assert copy.app is app
        assert copy.has_request is False


def test_app_context_repr(app):
    with app.app_context() as ctx:
        assert "AppContext" in repr(ctx)
