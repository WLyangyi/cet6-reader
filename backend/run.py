from __future__ import annotations

import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import uvicorn

# 默认只监听本机，保持原有双击启动的行为。
# 手机访问时，start-phone.bat 会设置 CET6_HOST=0.0.0.0 监听全部网卡。
HOST = os.environ.get("CET6_HOST", "127.0.0.1")
PORT = int(os.environ.get("CET6_PORT", "18766"))
URL = f"http://127.0.0.1:{PORT}"


def _local_ip() -> str:
    """获取局域网 IP，供同一 WiFi 下的手机访问。"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def _open_browser() -> None:
    time.sleep(1.6)
    webbrowser.open(URL)


if __name__ == "__main__":
    if HOST == "0.0.0.0":
        print("=" * 60)
        print("  手机模式已开启（已监听全部网卡）")
        print(f"  电脑访问: http://127.0.0.1:{PORT}")
        print(f"  手机访问: http://{_local_ip()}:{PORT}   (需连同一 WiFi)")
        print("  提示: 在手机浏览器打开上面的地址，菜单里选『添加到主屏幕』")
        print("=" * 60)
    else:
        threading.Thread(target=_open_browser, daemon=True).start()
    uvicorn.run("backend.main:app", host=HOST, port=PORT, log_level="info")
