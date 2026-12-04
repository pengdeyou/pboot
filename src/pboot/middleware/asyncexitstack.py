from contextlib import AsyncExitStack

from starlette.types import ASGIApp, Receive, Scope, Send


# Used mainly to close files after the request is done, dependencies are closed
# in their own AsyncExitStack
class AsyncExitStackMiddleware:
    def __init__(
        self, app: ASGIApp, context_name: str = "pboot_middleware_astack"
    ) -> None:
        self.app = app
        self.context_name = context_name

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        # 与 ``async with AsyncExitStack() as stack`` 完全等价（异常信息照样
        # 交给退出回调，可以被抑制），只是跳过 ``__aenter__`` 那次协程调用：
        # 它除了把 self 还回来什么都不做。
        stack = AsyncExitStack()
        scope[self.context_name] = stack
        try:
            await self.app(scope, receive, send)
        except BaseException as exc:  # noqa: BLE001 - 原样交回退出回调判断
            if not await stack.__aexit__(type(exc), exc, exc.__traceback__):
                raise
        else:
            await stack.__aexit__(None, None, None)
