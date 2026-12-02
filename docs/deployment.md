# 部署

Pboot 是 ASGI 应用，用 uvicorn、gunicorn 或任何 ASGI 服务器运行。

## uvicorn

```console
$ uvicorn app:app --host 0.0.0.0 --port 8000
```

生产环境建议多进程：

```console
$ uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

或者用 `pboot run`：

```console
$ pboot --app app run --host 0.0.0.0 --port 8000 --workers 4
```

## gunicorn

```console
$ gunicorn app:app -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000 -w 4
```

## 挂载在子路径

应用挂在 `/api` 下面时：

```console
$ uvicorn app:app --root-path /api
```

```python
app.root_path = "/api"
```

挂载到另一个 ASGI 应用里：

```python
from pboot import Pboot

main = Pboot(__name__)
main.mount("/api", api_app)
```

## 代理

在 Nginx 后面运行时代理头要透传：

```nginx
server {
    listen 80;
    server_name example.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 配置

生产环境不要把密钥写进代码：

```console
$ export PBOOT_SECRET_KEY=$(openssl rand -hex 32)
```

```python
app.config.from_prefixed_env()   # 读取 PBOOT_ 前缀的环境变量
```

常用配置：

| 配置 | 说明 |
| --- | --- |
| `SECRET_KEY` | 会话签名密钥，生产环境必须设置 |
| `SESSION_COOKIE_SECURE` | 生产环境建议设为 `True` |
| `SESSION_COOKIE_SAMESITE` | 跨站场景设 `None` 并配 `SESSION_COOKIE_DOMAIN` |
| `MAX_CONTENT_LENGTH` | 请求体大小上限，超过返回 413 |
| `DEBUG` | 调试模式，等价于 `app.debug` |

## 限制请求体大小

生产环境建议给请求体加一个上限，避免大包拖垮服务：

```python
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024   # 16 MB
```

也可以在创建应用时用构造参数（优先级更高）：

```python
app = Pboot(__name__, max_body_size=16 * 1024 * 1024)
```

超过上限的请求会得到 `413 Content Too Large`。

## 优雅退出

```python
import signal

from pboot import Pboot

app = Pboot(__name__)


@app.on_event("shutdown")
async def shutdown():
    ...
```

## 后台任务

进程内的后台任务只在单进程里可靠。需要可靠执行的任务建议交给
Celery、RQ、arq 之类的独立队列：

```python
from pboot import BackgroundTasks


@app.post("/send")
async def send(tasks: BackgroundTasks):
    tasks.add_task(do_work, payload)
    return {"scheduled": True}
```

## 健康检查

```python
@app.route("/health")
async def health():
    return {"status": "ok"}
```

## 检查清单

- [ ] 设置了 `SECRET_KEY`，且各进程一致
- [ ] `SESSION_COOKIE_SECURE = True`（HTTPS 环境）
- [ ] 用多进程或多实例部署
- [ ] 配置了代理头透传
- [ ] 关掉调试模式
