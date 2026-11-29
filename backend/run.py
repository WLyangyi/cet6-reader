from __future__ import annotations

import sys
import threading
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import uvicorn

HOST = "127.0.0.1"
PORT = 18766
URL = f"http://{HOST}:{PORT}"


def _open_browser() -> None:
    time.sleep(1.6)
    webbrowser.open(URL)


if __name__ == "__main__":
    threading.Thread(target=_open_browser, daemon=True).start()
    uvicorn.run("backend.main:app", host=HOST, port=PORT, log_level="info")
