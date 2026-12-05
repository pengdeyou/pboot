import types
from collections.abc import Callable
from enum import Enum
from typing import Any, TypeVar, Union

from pboot_web.validator import BaseModel
from pboot_web.validator.main import IncEx as IncEx

DecoratedCallable = TypeVar("DecoratedCallable", bound=Callable[..., Any])
UnionType = getattr(types, "UnionType", Union)
ModelNameMap = dict[type[BaseModel] | type[Enum], str]
DependencyCacheKey = tuple[Callable[..., Any] | None, tuple[str, ...], str]
