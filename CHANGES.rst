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
