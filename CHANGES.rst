Version 4.0.5
-------------

Released 2026-12-03

-   The command line interface now forces UTF-8 output, so that commands
    with non-ASCII help text can be listed and run on Windows consoles,
    which default to a legacy code page.

Version 4.0.4
-------------

Released 2026-12-03

-   Complete the Flask 3.x compatible API surface. The application class
    gains ``default_config``, ``testing``, ``has_static_folder``,
    ``add_template_filter`` / ``add_template_test`` / ``add_template_global``,
    ``query``, ``request_context``, ``handle_exception``, ``log_exception``,
    ``should_ignore_error``, ``async_to_sync``, ``asgi_app``,
    ``get_send_file_max_age``, ``auto_find_instance_path``,
    ``request_class``, ``response_class``, ``jinja_environment``,
    ``jinja_options``, ``test_client_class`` and ``test_cli_runner_class``.

-   Complete the blueprint API surface with ``endpoint``,
    ``register_error_handler``, ``add_app_template_filter`` /
    ``add_app_template_test`` / ``add_app_template_global``, ``query``,
    ``make_setup_state``, ``has_static_folder``, ``get_send_file_max_age``,
    ``open_resource`` and ``send_static_file``.

-   ``after_request`` now also runs for responses that did not match a
    route, such as 404 responses, the same way Flask does.

-   The test client supports ``websocket_connect``.

-   Add a full documentation set under ``docs/``, and a test module that
    runs every documented example so the docs cannot drift from the code.

Version 4.0.3
-------------

Released 2026-12-02

-   The version reported in the OpenAPI schema now follows the package
    version instead of being hard coded.

-   Add a regression test for a route registration order that could return
    404 for the Flask style routes.

Version 4.0.2
-------------

Released 2026-12-02

-   Fix the endpoint names of the FastAPI style routes registered on a
    blueprint. They are now prefixed with the blueprint name, so that
    ``url_for("api.item")`` works the same way as for the Flask style
    routes.

Version 4.0.1
-------------

Released 2026-12-02

-   Fix ``Response.status`` raising ``AttributeError``. Starlette's response
    has no ``reason_phrase``, the standard HTTP reason phrase is used
    instead.

-   Fix ``Blueprint.url_defaults`` being shadowed by the instance attribute
    of the same name, which made calling it raise ``TypeError``.

-   Fix JSON serialization of ``datetime.date`` values, which raised
    ``AttributeError`` in ``http_date``.

-   Fix the default logging handler, which was given the error stream
    function instead of the stream itself, so every log record failed.

-   Fix ``pboot run --reload``, which required the ``--app`` value to be
    given as ``module:attribute``. A plain module name is resolved
    automatically now, and application factories are supported.

-   Add ``pboot --version``.

-   Type check the Pboot specific code with mypy in strict mode, and keep
    the public API of Pboot 3.x importable from ``pboot.app``,
    ``pboot.typing``, ``pboot.debughelpers`` and ``pboot.sansio``.

Version 4.0.0
-------------

Released 2026-12-02

-   The framework core is rebuilt on FastAPI, Starlette and Pydantic.
    The WSGI layer, Werkzeug dependency and Flask compatibility shim of
    Pboot 3.x are replaced by an ASGI stack.

-   The application class keeps the Flask style API, and adds the FastAPI
    features: type driven validation, dependency injection, automatic
    OpenAPI schema and interactive documentation.

-   Two routing styles can be mixed in one application. Paths that use the
    Flask syntax, such as ``/users/<int:user_id>``, are registered as
    Flask style routes. Paths that use the FastAPI syntax, such as
    ``/users/{user_id}``, are registered as API routes.

-   The request body is read asynchronously. ``await request.form()``,
    ``await request.json()`` and ``await request.values()`` replace the
    synchronous attributes of Pboot 3.x.

-   The development server is uvicorn. ``pboot run`` accepts ``--host``,
    ``--port``, ``--reload``, ``--workers`` and ``--root-path``.

-   The test client is backed by Starlette's ``TestClient`` and keeps the
    Flask style ``data``, ``status_code``, ``headers`` and ``json()``
    attributes.

-   Werkzeug is no longer a dependency. The few helpers that were used
    from it live in ``pboot._datastructures`` now.
