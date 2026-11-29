# -*- coding: utf-8 -*-
"""打一个免安装的 Windows 复习包（内置 Python + TinyCC）。

用法: python tools/make_portable.py
产物: build/CQUT-C-Review-Portable-v1.0.0.zip

需要联网下载两个官方压缩包（首次运行会缓存到 build/cache/）：
  - Python embeddable 3.12.8（约 11 MB）
  - TinyCC 0.9.27 win64（约 0.5 MB）
"""
import os
import shutil
import sys
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")
CACHE = os.path.join(BUILD, "cache")
PKG_NAME = "CQUT-C语言期末复习包"
VERSION = "v1.0.0"

PY_URL = "https://www.python.org/ftp/python/3.12.8/python-3.12.8-embed-amd64.zip"
TCC_URL = "https://download.savannah.gnu.org/releases/tinycc/tcc-0.9.27-win64-bin.zip"


def download(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 100000:
        print("缓存命中", os.path.basename(dest))
        return
    print("下载", url)
    urllib.request.urlretrieve(url, dest)
    print("  -> %.1f MB" % (os.path.getsize(dest) / 1024 / 1024))


def main():
    os.makedirs(CACHE, exist_ok=True)
    py_zip = os.path.join(CACHE, "python-embed.zip")
    tcc_zip = os.path.join(CACHE, "tcc.zip")
    download(PY_URL, py_zip)
    download(TCC_URL, tcc_zip)

    pkg = os.path.join(BUILD, PKG_NAME)
    if os.path.isdir(pkg):
        shutil.rmtree(pkg)
    os.makedirs(pkg)
    os.makedirs(os.path.join(pkg, "runtime"))
    os.makedirs(os.path.join(pkg, "tcc"))

    with zipfile.ZipFile(py_zip) as z:
        z.extractall(os.path.join(pkg, "runtime"))
    tmp_tcc = os.path.join(BUILD, "_tcc_tmp")
    if os.path.isdir(tmp_tcc):
        shutil.rmtree(tmp_tcc)
    with zipfile.ZipFile(tcc_zip) as z:
        z.extractall(tmp_tcc)
    inner = os.path.join(tmp_tcc, "tcc")
    for name in os.listdir(inner):
        if name in ("doc", "examples"):
            continue
        shutil.move(os.path.join(inner, name), os.path.join(pkg, "tcc", name))
    shutil.rmtree(tmp_tcc)

    shutil.copyfile(os.path.join(ROOT, "dist", "C语言期末复习攻略.html"),
                    os.path.join(pkg, "C语言期末复习攻略.html"))
    shutil.copyfile(os.path.join(ROOT, "runner", "code_runner.py"),
                    os.path.join(pkg, "code_runner.py"))
    shutil.copyfile(os.path.join(ROOT, "runner", "启动编译器.bat"),
                    os.path.join(pkg, "启动复习.bat"))
    shutil.copyfile(os.path.join(ROOT, "portable", "使用说明.txt"),
                    os.path.join(pkg, "使用说明.txt"))
    shutil.copyfile(os.path.join(ROOT, "portable", "开源许可.txt"),
                    os.path.join(pkg, "开源许可.txt"))

    out = os.path.join(BUILD, "CQUT-C-Review-Portable-%s.zip" % VERSION)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for folder, _, files in os.walk(pkg):
            for f in files:
                full = os.path.join(folder, f)
                rel = os.path.relpath(full, BUILD)
                z.write(full, rel)
    print("生成", out, "%.1f MB" % (os.path.getsize(out) / 1024 / 1024))


if __name__ == "__main__":
    main()
