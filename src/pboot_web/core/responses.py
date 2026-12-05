import importlib
from typing import Any, Protocol, cast

from pboot_web.kernel.responses import FileResponse as FileResponse  # noqa
from pboot_web.kernel.responses import HTMLResponse as HTMLResponse  # noqa
from pboot_web.kernel.responses import JSONResponse as JSONResponse  # noqa
from pboot_web.kernel.responses import PlainTextResponse as PlainTextResponse  # noqa
from pboot_web.kernel.responses import RedirectResponse as RedirectResponse  # noqa
from pboot_web.kernel.responses import Response as Response  # noqa
from pboot_web.kernel.responses import StreamingResponse as StreamingResponse  # noqa
from pboot_web.typing import deprecated

from pboot_web.core.exceptions import PbootDeprecationWarning
from pboot_web.core.sse import EventSourceResponse as EventSourceResponse  # noqa


class _UjsonModule(Protocol):
    def dumps(self, __obj: Any, *, ensure_ascii: bool = ...) -> str: ...


class _OrjsonModule(Protocol):
    OPT_NON_STR_KEYS: int
    OPT_SERIALIZE_NUMPY: int

    def dumps(self, __obj: Any, *, option: int = ...) -> bytes: ...


try:
    ujson = cast(_UjsonModule, importlib.import_module("ujson"))
except ModuleNotFoundError:  # pragma: nocover
    ujson = None  # type: ignore[assignment]


try:
    orjson = cast(_OrjsonModule, importlib.import_module("orjson"))
except ModuleNotFoundError:  # pragma: nocover
    orjson = None  # type: ignore[assignment]


@deprecated(
    "UJSONResponse is deprecated, Pboot now serializes data directly to JSON "
    "bytes via Pydantic when a return type or response model is set, which is "
    "faster and doesn't need a custom response class. Read more in the Pboot "
    "docs: https://pboot_web.tiangolo.com/advanced/custom-response/#orjson-or-response-model "
    "and https://pboot_web.tiangolo.com/tutorial/response-model/",
    category=PbootDeprecationWarning,
    stacklevel=2,
)
class UJSONResponse(JSONResponse):
    """JSON response using the ujson library to serialize data to JSON.

    **Deprecated**: `UJSONResponse` is deprecated. Pboot now serializes data
    directly to JSON bytes via Pydantic when a return type or response model is
    set, which is faster and doesn't need a custom response class.

    Read more in the
    [Pboot docs for Custom Response](https://pboot_web.tiangolo.com/advanced/custom-response/#orjson-or-response-model)
    and the
    [Pboot docs for Response Model](https://pboot_web.tiangolo.com/tutorial/response-model/).

    **Note**: `ujson` is not included with Pboot and must be installed
    separately, e.g. `pip install ujson`.
    """

    def render(self, content: Any) -> bytes:
        assert ujson is not None, "ujson must be installed to use UJSONResponse"
        return ujson.dumps(content, ensure_ascii=False).encode("utf-8")


@deprecated(
    "ORJSONResponse is deprecated, Pboot now serializes data directly to JSON "
    "bytes via Pydantic when a return type or response model is set, which is "
    "faster and doesn't need a custom response class. Read more in the Pboot "
    "docs: https://pboot_web.tiangolo.com/advanced/custom-response/#orjson-or-response-model "
    "and https://pboot_web.tiangolo.com/tutorial/response-model/",
    category=PbootDeprecationWarning,
    stacklevel=2,
)
class ORJSONResponse(JSONResponse):
    """JSON response using the orjson library to serialize data to JSON.

    **Deprecated**: `ORJSONResponse` is deprecated. Pboot now serializes data
    directly to JSON bytes via Pydantic when a return type or response model is
    set, which is faster and doesn't need a custom response class.

    Read more in the
    [Pboot docs for Custom Response](https://pboot_web.tiangolo.com/advanced/custom-response/#orjson-or-response-model)
    and the
    [Pboot docs for Response Model](https://pboot_web.tiangolo.com/tutorial/response-model/).

    **Note**: `orjson` is not included with Pboot and must be installed
    separately, e.g. `pip install orjson`.
    """

    def render(self, content: Any) -> bytes:
        assert orjson is not None, "orjson must be installed to use ORJSONResponse"
        return orjson.dumps(
            content, option=orjson.OPT_NON_STR_KEYS | orjson.OPT_SERIALIZE_NUMPY
        )
