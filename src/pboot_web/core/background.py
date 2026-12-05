from collections.abc import Callable
from typing import Annotated, Any

from pboot_web.typing.doc import Doc
from pboot_web.kernel.background import BackgroundTasks as StarletteBackgroundTasks
from pboot_web.typing import ParamSpec

from pboot_web.core.telemetry._api import _operation

P = ParamSpec("P")


class BackgroundTasks(StarletteBackgroundTasks):
    """
    A collection of background tasks that will be called after a response has been
    sent to the client.

    Read more about it in the
    [Pboot docs for Background Tasks](https://pboot_web.tiangolo.com/tutorial/background-tasks/).

    ## Example

    ```python
    from pboot_web import BackgroundTasks, Pboot

    app = Pboot()


    def write_notification(email: str, message=""):
        with open("log.txt", mode="w") as email_file:
            content = f"notification for {email}: {message}"
            email_file.write(content)


    @app.post("/send-notification/{email}")
    async def send_notification(email: str, background_tasks: BackgroundTasks):
        background_tasks.add_task(write_notification, email, message="some notification")
        return {"message": "Notification sent in the background"}
    ```
    """

    def add_task(
        self,
        func: Annotated[
            Callable[P, Any],
            Doc(
                """
                The function to call after the response is sent.

                It can be a regular `def` function or an `async def` function.
                """
            ),
        ],
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> None:
        """
        Add a function to be called in the background after the response is sent.

        Read more about it in the
        [Pboot docs for Background Tasks](https://pboot_web.tiangolo.com/tutorial/background-tasks/).
        """
        return super().add_task(func, *args, **kwargs)

    async def __call__(self) -> None:
        for task in self.tasks:
            with _operation(name="background_task", function=task.func):
                await task()
