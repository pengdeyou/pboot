# 命令行

安装后可以使用 `pboot` 命令。

```console
$ pboot --help
```

## 指定应用

```console
$ pboot --app myapp run
$ pboot --app "myapp.app:app" run
```

也可以用环境变量：

```console
$ export PBOOT_APP=myapp.app
$ pboot run
```

`--app` 支持三种写法：

| 写法 | 含义 |
| --- | --- |
| `myapp` | 在模块 `myapp` 里找名为 `app` 的应用 |
| `myapp:app` | 模块 `myapp` 里名为 `app` 的对象 |
| `myapp:create_app` | 模块 `myapp` 里的工厂函数 |

当前工作目录会自动加入模块搜索路径，所以在项目根目录里直接写
`pboot --app app run` 就能加载同目录下的 `app.py`。

## run

```console
$ pboot run --host 0.0.0.0 --port 8000 --reload
```

| 参数 | 说明 |
| --- | --- |
| `--host` | 监听地址，默认 `127.0.0.1` |
| `--port` | 监听端口，默认 `8000` |
| `--reload` | 代码变更后自动重载 |
| `--workers` | 工作进程数 |
| `--root-path` | ASGI 根路径，用于挂载在子路径下 |

`--reload` 需要应用能被按名字导入，所以 `--app` 要写成可导入的形式。

## routes

列出所有注册的路由：

```console
$ pboot routes
GET  /api/items/{item_id}   api.item
GET  /hello/{name}           hello
GET  /openapi.json           openapi
GET  /docs                   swagger_ui_html
```

选项：`--sort endpoint|methods|rule`、`--all-methods`（显示 HEAD/OPTIONS）。

## shell

在应用上下文里启动交互式 shell：

```console
$ pboot shell
Python 3.13.0 on darwin
App: myapp
>>> current_app
<Pboot ...>
```

## 应用自定义命令

扩展可以用 `app.cli` 注册自己的命令：

```python
@app.cli.command()
def seed():
    """填充数据库。"""
    from pboot import current_app

    click.echo(f"seeding {current_app.name}")
```

```console
$ pboot seed
seeding myapp
```

命令会自动在应用上下文里执行。自定义命令也会出现在 `pboot --help` 里。

## 调试模式

```console
$ pboot --debug run
```

或者设置环境变量：

```console
$ export PBOOT_DEBUG=1
```

## 环境变量

| 变量 | 说明 |
| --- | --- |
| `PBOOT_APP` | 要加载的应用 |
| `PBOOT_DEBUG` | 开启调试模式 |
| `PBOOT_SKIP_DOTENV` | 跳过 `.env` 加载 |
