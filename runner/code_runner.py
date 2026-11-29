# -*- coding: utf-8 -*-
"""本机 C 语言编译运行服务（只用标准库）。

- 打开 http://127.0.0.1:8766/ 就是复习页
- 页面里的「运行」按钮会 POST /api/run，这里用本机 gcc 真编译、真运行
- 只监听 127.0.0.1，不对外网开放

用法：python code_runner.py   （或双击「启动编译器.bat」）
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HOST = "127.0.0.1"
PORT = int(os.environ.get("C_RUNNER_PORT", "8766"))
ROOT = os.path.dirname(os.path.abspath(__file__))
PAGE = "C语言期末复习攻略.html"
MAX_CODE = 200 * 1024
MAX_STDIN = 64 * 1024
MAX_OUT = 64 * 1024
RUN_TIMEOUT = 5.0
COMPILE_TIMEOUT = 20.0
SLOTS = threading.Semaphore(2)


def decode(b: bytes) -> str:
    for enc in ("utf-8", "gbk"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            continue
    return b.decode("utf-8", "replace")


def find_compiler():
    """优先用随包携带的 tcc，其次用系统 PATH 里的 gcc。"""
    tcc = os.path.join(ROOT, "tcc", "tcc.exe")
    if os.path.isfile(tcc):
        return ("tcc", tcc)
    try:
        r = subprocess.run(["gcc", "--version"], capture_output=True, timeout=5)
        if r.returncode == 0:
            return ("gcc", "gcc")
    except Exception:
        pass
    return (None, None)


COMPILER_KIND, COMPILER_PATH = find_compiler()


def compiler_version() -> str:
    if COMPILER_KIND == "tcc":
        return "TinyCC 0.9.27（随包携带，免安装）"
    if COMPILER_KIND == "gcc":
        try:
            r = subprocess.run(["gcc", "--version"], capture_output=True, timeout=5)
            return decode(r.stdout).splitlines()[0]
        except Exception as e:  # noqa: BLE001
            return "gcc（%s）" % e
    return "未找到编译器"


def compile_and_run(code: str, stdin: str) -> dict:
    if not code.strip():
        return {"ok": False, "stderr": "代码是空的。"}
    if len(code) > MAX_CODE:
        return {"ok": False, "stderr": "代码太长（上限 200KB）。"}
    if len(stdin) > MAX_STDIN:
        return {"ok": False, "stderr": "输入太长（上限 64KB）。"}

    tmp = tempfile.mkdtemp(prefix="cqut_c_")
    try:
        src = os.path.join(tmp, "main.c")
        exe = os.path.join(tmp, "main.exe")
        with open(src, "w", encoding="utf-8") as fh:
            fh.write(code)

        t0 = time.time()
        if COMPILER_KIND == "tcc":
            cmd = [COMPILER_PATH, "-std=c99", "-w", "-o", exe, src]
        elif COMPILER_KIND == "gcc":
            cmd = [COMPILER_PATH, "-std=gnu11", "-O2", "-w", "-o", exe, src]
        else:
            return {"ok": False, "stderr": "没有找到编译器：本机既没有随包的 tcc，也没有 PATH 里的 gcc。"}
        try:
            cr = subprocess.run(cmd, cwd=tmp, capture_output=True, timeout=COMPILE_TIMEOUT)
        except subprocess.TimeoutExpired:
            return {"ok": False, "stderr": "编译超时。"}
        except FileNotFoundError:
            return {"ok": False, "stderr": "编译器无法启动：%s" % COMPILER_PATH}
        def clean(msg):
            for v in (tmp + os.sep, tmp.replace(os.sep, "/") + "/", tmp):
                msg = msg.replace(v, "")
            return msg
        if cr.returncode != 0:
            err = clean(decode(cr.stderr)[:MAX_OUT])
            return {"ok": False, "stderr": err or "编译失败。"}
        warn = decode(cr.stderr)[:2000].strip()
        compile_ms = int((time.time() - t0) * 1000)

        try:
            rr = subprocess.run(
                [exe], cwd=tmp, input=stdin.encode("utf-8"),
                capture_output=True, timeout=RUN_TIMEOUT,
            )
            out = decode(rr.stdout)[:MAX_OUT]
            err = clean(decode(rr.stderr)[:MAX_OUT])
            exit_code = rr.returncode
            timed_out = False
        except subprocess.TimeoutExpired as e:
            out = decode(e.stdout or b"")[:MAX_OUT]
            err = "程序运行超过 %.0f 秒，已强制结束（可能有死循环，或在等更多输入）。" % RUN_TIMEOUT
            exit_code = -1
            timed_out = True
        return {
            "ok": True, "stdout": out, "stderr": err, "exit": exit_code,
            "timeMs": int((time.time() - t0) * 1000), "compileMs": compile_ms,
            "timedOut": timed_out,
        }
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class Handler(BaseHTTPRequestHandler):
    server_version = "CQUTCoder/1.0"

    def log_message(self, fmt, *args):  # 安静一点
        pass

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == "/api/ping":
            v = compiler_version()
            self._json({"ok": True, "gcc": v, "gccOk": COMPILER_KIND is not None,
                        "compiler": COMPILER_KIND or "", "root": ROOT})
            return
        name = urllib.parse.unquote(path.lstrip("/")) or PAGE
        if name in ("", "/"):
            name = PAGE
        full = os.path.normpath(os.path.join(ROOT, name))
        if not full.startswith(ROOT) or not full.lower().endswith((".html", ".css", ".js")):
            self._json({"ok": False, "error": "not found"}, 404)
            return
        if not os.path.isfile(full):
            self._json({"ok": False, "error": "not found: " + name}, 404)
            return
        with open(full, "rb") as fh:
            body = fh.read()
        ctype = "text/html; charset=utf-8" if full.endswith(".html") else "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        if path != "/api/run":
            self._json({"ok": False, "error": "not found"}, 404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_CODE + MAX_STDIN + 4096:
            self._json({"ok": False, "stderr": "请求体为空或过大。"}, 400)
            return
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            self._json({"ok": False, "stderr": "请求格式错误。"}, 400)
            return
        code = data.get("code") or ""
        stdin = data.get("stdin") or ""
        with SLOTS:
            result = compile_and_run(code, stdin)
        self._json(result)


def main():
    print("=" * 56)
    print(" C 语言期末复习 · 本机编译器服务")
    print(" 编译器:", compiler_version())
    print(" 页面: http://%s:%d/" % (HOST, PORT))
    print(" 关闭这个窗口就停止服务")
    print("=" * 56)
    try:
        srv = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError as e:
        print("端口 %d 被占用（%s）。可能已经开着一个了，直接访问页面即可。" % (PORT, e))
        input("按回车退出…")
        return
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")


if __name__ == "__main__":
    main()
