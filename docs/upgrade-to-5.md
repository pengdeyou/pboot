# 升级到 Pboot 5.0

5.0 只做一件事：**把导入包名改短**。框架的行为、类名、函数签名、配置项都没有变，
所以要改的就是业务代码里的 `import` 和一条启动命令。发行版名仍然是 `pboot`，
`pip install pboot` 不变，`pboot run` 不变。

## 四个包的新旧对照

| 旧写法 | 新写法 | 发行版 |
| --- | --- | --- |
| `from pboot import Pboot` | `from core import Pboot` | `pboot>=5.0.0` |
| `from starlette import Request` | `from kernel import Request` | `pboot-kernel>=1.10.0` |
| `from pydantic import BaseModel` | `from validator import BaseModel` | `pboot-validator>=1.0.2` |
| `from jinja2 import ...` | `from view import ...` | `pboot-view>=3.1.6.2` |

四个导入名都只有一词，和发行版名 `pboot-kernel` / `pboot-validator` / `pboot-view` 对得上，
`core` 是框架本体的包名。

## 需要手工改的地方

**1. 业务代码的 import。** 批量改可以用：

```console
$ grep -rln "from pboot\|import pboot" --include="*.py" . \
  | xargs sed -i '' -e 's/from pboot import/from core import/g' \
                      -e 's/from pboot\./from core./g' \
                      -e 's/^import pboot$/import core/g'
```

Linux 上把 `sed -i ''` 写成 `sed -i`。

**2. 启动命令。** `python -m pboot` 改成 `python -m core`。
`pboot run`、`pboot routes`、`pboot shell` 这些命令行入口**没有变**。

**3. Pydantic 模型。** 如果你的模型是 `from pydantic import BaseModel` 建的，
必须改成 `from validator import BaseModel`。这一步不能省：

- 真 pydantic 建的模型不继承 `validator.BaseModel`，也没有 core schema 钩子，框架
  判断不出它是模型，会把它当成标量、提升成 query 参数。表现是一个正常的 JSON
  `POST` 返回 `422 {"loc": ["query", "item"], "type": "missing"}`。
- 5.0 起这个坑会在注册路由时就报错，抛 `ForeignModelError` 并提示改成
  `from validator import BaseModel`，不会再静默出错。

`validator` 对外暴露的就是 pydantic 2.14 的 API：`Field`、`model_validator`、
`TypeAdapter`、`ValidationError`、`model_json_schema` 都在，行为一致。

**4. 模板引擎。** 只用 `render_template` 和 `|filter` 的话不用改。如果业务代码直接
操作 Jinja 对象（自定义 `Environment`、注册 extension、`from jinja2 import Markup` 之类），
把 `jinja2` 换成 `view`，模块结构和类名与 Jinja2 3.1.6 完全一致。

**5. ASGI 中间件。** 直接写过 `starlette` 中间件的，把 `from starlette` 换成
`from kernel`。四个 `scope` 键**故意保留** `starlette.` 前缀
（`starlette.exception_handlers`、`starlette.max_body_size`、
`starlette._body_limit_responder`、`starlette.opentelemetry`），因为第三方中间件
按这些键读写，不要跟着改。

## 依赖清单的变化

```diff
- starlette>=1.6.0
- pydantic>=2.9.0
- jinja2>=3.1.6
+ pboot-kernel>=1.10.0
+ pboot-validator>=1.0.2
+ pboot-view>=3.1.6.2
```

`pydantic-core` 仍然来自 PyPI：它是 Rust 编译产物，没法 fork，`pboot-validator` 只是
按版本 pin 住它。所以"完全不依赖第三方"这句话不成立，去掉的是三个**纯 Python 的**
上游包。

## 升级后自检

```console
$ python -c "from core import Pboot; import core; print(core.__version__)"
$ pboot routes
$ python -m core --help
```

跑一遍自己的测试，重点看三处：带 JSON 体的 `POST`（验第 3 条）、用到模板的页面
（验第 4 条）、自定义中间件（验第 5 条）。