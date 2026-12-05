# 代码结构

Pboot 的源码只有两类东西：**公开面** 和 **内部实现**。公开面就是 `pboot` 包的
`__init__.py`（`from pboot import Pboot`），内部实现都在 `pboot.core` 里；
`pboot.kernel`、`pboot.validator`、`pboot.view` 是三个独立发行的自研组件。

```
src/pboot/core/
├── __init__.py          # 框架本体的名字出口（对外由 pboot/__init__.py 再导出）
├── app.py               # Pboot 应用对象（Flask 的 flask.app 对位）
├── cli.py               # 命令行（pboot.core.cli）
├── exceptions.py routing.py params.py param_functions.py
├── requests.py responses.py datastructures.py websockets.py sse.py
├── staticfiles.py testclient.py testing.py encoders.py types.py typing.py
├── concurrency.py background.py views.py
├── config.py ctx.py globals.py helpers.py blueprints.py sessions.py
├── signals.py templating.py wrappers.py logging.py debughelpers.py
├── middleware/ security/ openapi/ telemetry/ json/ dependencies/ _compat/
└── _internal/           # 内部实现，不构成兼容承诺
```

## 三条规则

**一、根目录的文件名就是导入契约。** 根目录每一个模块都对应一个别人认识的名字：
要么与 Flask 对位（`pboot.core.config`、`pboot.core.globals`、`pboot.core.blueprints`、
`pboot.core.sessions`…），要么与 FastAPI/Starlette 对位（`pboot.core.routing`、
`pboot.core.responses`、`pboot.core.datastructures`…）。两者都是给用户写的代码用，
所以它们留在根目录，且不轻易改名。

**二、`_internal/` 里的东西随时可变。** 引擎实现（`applications`、`flask_compat`、
`utils`、`exception_handlers`）、Werkzeug 的替代品（`local`、`importer`、
`structures`）、限流与限额（`body_limit`、`form_limits`）、模板实现（`jinja`）、
版本号（`version`）、以及 3.x 的 `sansio` 兼容别名，都在这里。它们的模块名可以在
任何小版本里调整，不构成兼容承诺。

**三、跨层只用绝对导入。** 从 `_internal/` 往外引用一律写
`from pboot.core.routing import …`，不写相对路径，读代码时不用数点。

## 什么时候该放哪

| 你要加的东西 | 放哪 |
| --- | --- |
| 用户会 `import` 的新模块（新协议对象、新响应类型） | 根目录，并在 `__init__.py` 导出 |
| 现有模块的实现细节、辅助函数 | 已有模块内部，或 `_internal/` |
| 新的中间件 | `middleware/` |
| 新的安全方案 | `security/` |
| OpenAPI 相关模型与文档页 | `openapi/` |
| 遥测（OpenTelemetry） | `telemetry/` |
| pydantic 版本差异的适配 | `_compat/` |

判断标准很简单：**用户会写这行 import 吗？** 会，就放根目录；不会，就放 `_internal/`。

## 从旧版本迁移路径

4.3.x 里这些模块曾在根目录，现在移进了 `_internal/`。按表替换即可，
名字本身没变。

| 旧路径 | 新路径 |
| --- | --- |
| `pboot.core.applications` | `pboot.core._internal.applications` |
| `pboot.core.compat` | `pboot.core._internal.flask_compat` |
| `pboot.core.utils` | `pboot.core._internal.utils` |
| `pboot.core.exception_handlers` | `pboot.core._internal.exception_handlers` |
| `pboot.core.logger` | `pboot.core._internal.logger` |
| `pboot.core._datastructures` | `pboot.core._internal.structures` |
| `pboot.core._local` | `pboot.core._internal.local` |
| `pboot.core._import` | `pboot.core._internal.importer` |
| `pboot.core._version` | `pboot.core._internal.version` |
| `pboot.core._body_limit` | `pboot.core._internal.body_limit` |
| `pboot.core._form_limits` | `pboot.core._internal.form_limits` |
| `pboot.core._templating_impl` | `pboot.core._internal.jinja` |
| `pboot.core.sansio.*` | `pboot.core._internal.sansio.*` |

两条建议：

- 这些路径本来就不是给人用的。真正需要的东西基本都在 `from pboot import …` 里，
  先查 `core/__init__.py` 有没有导出，能用就别引模块。
- 迁移时直接全局搜索 `from pboot.core.` 和 `import core.`，命中上表的就替换；
  没命中的说明是公开路径，不用动。
