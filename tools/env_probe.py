#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""环境自检：确认 Axure / Node 运行时 / 项目内 venv / 编译链是否就位。

用法: python env_probe.py [--repo <zee-rp 目录>] [--venv <venv 目录>]
"""
import argparse
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def find_axure():
    roots = [r"C:\Program Files (x86)\Axure", r"C:\Program Files\Axure"]
    hits = []
    for r in roots:
        if os.path.isdir(r):
            pat = os.path.join(r, "**", "AxureRP*.exe")
            for exe in sorted(glob.glob(pat, recursive=True)):
                hits.append(exe)
    return hits


def node_candidates():
    local = os.environ.get("LOCALAPPDATA", "")
    cands = []
    if local:
        cands.append(os.path.join(local, "Programs", "MiniMax Code", "MiniMax Code.exe"))
        cands.append(os.path.join(local, "Programs", "Microsoft VS Code", "Code.exe"))
        cands.append(os.path.join(local, "Programs", "cursor", "Cursor.exe"))
    return [c for c in cands if os.path.isfile(c)]


def probe_node(exe):
    env = dict(os.environ)
    env["ELECTRON_RUN_AS_NODE"] = "1"
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, text=True,
                             timeout=25, env=env)
        return (out.stdout or out.stderr).strip().splitlines()[0][:60]
    except Exception as exc:
        return "probe failed: %s" % exc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.join(HERE, "zee-rp-main"))
    ap.add_argument("--venv", default=os.path.join(HERE, "venv"))
    args = ap.parse_args()

    print("=" * 62)
    print("Axure 项目生成工具包 - 环境自检")
    print("=" * 62)
    print("-- Axure --")
    ax = find_axure()
    if not ax:
        print("  [MISS] 未找到 Axure RP 安装")
    for exe in ax:
        print("  [ OK ] %s" % exe)
    print("  提示: 若界面显示 View only (试用过期), 只能浏览与渲染, 不能点击交互, 也不能发布导出 HTML/Word。")
    print("-- Node 运行时 (借 Electron) --")
    cands = node_candidates()
    if not cands:
        print("  [MISS] 未找到可借用的 Electron 运行时")
    for exe in cands:
        print("  [ OK ] %s  ->  %s" % (exe, probe_node(exe)))
    print("  用法: 设 ELECTRON_RUN_AS_NODE=1 后可直接当 node 调用")
    print("-- 项目内 venv --")
    py = os.path.join(args.venv, "Scripts", "python.exe")
    if os.path.isfile(py):
        print("  [ OK ] %s" % py)
        try:
            code = "import PIL, numpy; print('Pillow + numpy present')"
            out = subprocess.run([py, "-c", code], capture_output=True,
                                 text=True, timeout=60)
            print("         %s" % (out.stdout.strip() or out.stderr.strip()[:120]))
        except Exception as exc:
            print("         依赖检查失败: %s" % exc)
    else:
        print("  [MISS] %s (运行 bootstrap.ps1 创建)" % py)
    print("-- 编译链 zee-rp --")
    need = ["scripts/proto.mjs", "scripts/rp-read.mjs", "references/rp-language.md"]
    miss = []
    for n in need:
        if not os.path.isfile(os.path.join(args.repo, n.replace("/", os.sep))):
            miss.append(n)
    if miss:
        print("  [MISS] %s 缺少: %s" % (args.repo, ", ".join(miss)))
    else:
        print("  [ OK ] %s" % args.repo)
    print("=" * 62)
    return 0


if __name__ == "__main__":
    sys.exit(main())
