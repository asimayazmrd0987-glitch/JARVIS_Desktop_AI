"""Desktop child process. Hand the bound port and token to Electron via a private pipe."""

import json
import socket
import sys
import threading

import uvicorn

from .config import Settings
from .server import create_app


def main():
    cfg = Settings()
    cfg.prepare()
    server = uvicorn.Server(
        uvicorn.Config(
            create_app(cfg),
            host="127.0.0.1",
            port=cfg.port,
            access_log=False,
            proxy_headers=False,
            ws_max_size=4096,
            ws_per_message_deflate=False,
            limit_concurrency=48,
            timeout_graceful_shutdown=5,
            log_level="warning",
        )
    )
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", cfg.port))
        sock.listen(64)
        # Never print a token in a terminal. Electron supplies stdin/stdout pipes.
        if sys.stdin.isatty() or sys.stdout.isatty():
            raise SystemExit("Run python -m jarvis serve in a terminal.")
        print(
            json.dumps({"port": cfg.port, "token": cfg.token(), "timeout": cfg.model_timeout + 35}),
            flush=True,
        )

        def watch():
            sys.stdin.buffer.read(1)
            server.should_exit = True

        threading.Thread(target=watch, name="desktop-owner", daemon=True).start()
        server.run(sockets=[sock])


if __name__ == "__main__":
    main()
