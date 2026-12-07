#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""案例分析器: 批量分析用户提供的 .rp 案例, 产出结构对照表。

用途: 拿到往期 .rp 作业后, 一键读出页数 / 母版数 / 面板状态数 / 元件数,
      用于评估自身体量差距, 也用于研究参考工程的结构。

用法:
  python analyze_samples.py <目录或文件...> [--repo <zee-rp 目录>] [--out <报告.json>]

说明:
  - RP 9 及以后的二进制容器用 zee-rp 的 rp-read.mjs 解析;
  - RP 8 及更早的 ZIP 容器直接解压统计;
  - 两种格式都会进入同一张对照表。
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))


def find_node():
    """找一个可用的 node: 先看 PATH, 再借 Electron。"""
    env = dict(os.environ)
    for name in ("node", "node.exe"):
        try:
            out = subprocess.run([name, "--version"], capture_output=True,
                                 text=True, timeout=15, env=env)
            if out.returncode == 0:
                return [name], env
        except Exception:
            pass
    local = os.environ.get("LOCALAPPDATA", "")
    cands = []
    if local:
        cands.append(os.path.join(local, "Programs", "MiniMax Code", "MiniMax Code.exe"))
        cands.append(os.path.join(local, "Programs", "Microsoft VS Code", "Code.exe"))
        cands.append(os.path.join(local, "Programs", "cursor", "Cursor.exe"))
    for exe in cands:
        if not os.path.isfile(exe):
            continue
        env2 = dict(env)
        env2["ELECTRON_RUN_AS_NODE"] = "1"
        try:
            out = subprocess.run([exe, "--version"], capture_output=True,
                                 text=True, timeout=20, env=env2)
            if out.returncode == 0:
                return [exe], env2
        except Exception:
            pass
    return None, env


def is_zip_rp(path):
    with open(path, "rb") as fh:
        return fh.read(2) == b"PK"


def analyze_zip(path):
    info = {"format": "ZIP (RP 8 及更早)", "pages": None, "masters": None}
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            info["entries"] = len(names)
            # RP8 的 ZIP 结构: Page/<2位>/<guid32>/<guid32>.rppkg, 页面按 guid 去重
            pg = set()
            ms = set()
            for n in names:
                parts = n.split("/")
                if len(parts) >= 3 and parts[0] == "Page":
                    pg.add(parts[2])
                elif len(parts) >= 3 and parts[0] == "Master":
                    ms.add(parts[2])
            info["pages"] = len(pg)
            info["masters"] = len(ms)
            info["has_assets"] = any(n.startswith("data/") for n in names)
    except Exception as exc:
        info["error"] = str(exc)
    return info
def analyze_binary(path, node_cmd, env, repo):
    reader = os.path.join(repo, "scripts", "rp-read.mjs")
    if not os.path.isfile(reader):
        return {"format": "binary", "error": "找不到 rp-read.mjs: %s" % reader}
    try:
        out = subprocess.run(node_cmd + [reader, path, "--json"],
                             capture_output=True, timeout=900, env=env)
        # 按字节取回再按 utf-8 解码: Windows 默认编码是 GBK, 直接 text=True 会解码失败
        raw = (out.stdout or b"").decode("utf-8", errors="replace")
        i = raw.find("{")
        if i < 0:
            return {"format": "binary", "error": "rp-read 无输出",
                    "stderr": (out.stderr or "")[:200]}
        d = json.loads(raw[i:])
        c = d.get("counts", {})
        rec = d.get("records", {})
        return {
            "format": d.get("format", "binary"),
            "bytes": d.get("bytes"),
            "records_total": rec.get("total"),
            "records_parsed": rec.get("parsed"),
            "unparseable": rec.get("unparseable"),
            "pages": c.get("pages"),
            "masters": c.get("masters"),
            "widgets": c.get("widgets"),
            "dynamic_panels": c.get("dynamicPanels"),
            "panel_states": c.get("panelStates"),
            "interactions": c.get("interactions"),
            "actions": c.get("actions"),
            "global_variables": c.get("globalVariables"),
            "dangling_refs": c.get("danglingRefs"),
            "problems": len(d.get("problems", [])),
            "page_names": [p.get("name") for p in
                           d.get("sitemap", {}).get("pages", [])],
        }
    except Exception as exc:
        return {"format": "binary", "error": str(exc)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("targets", nargs="+")
    ap.add_argument("--repo", default=os.path.join(HERE, "zee-rp-main"))
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    files = []
    for t in args.targets:
        if os.path.isdir(t):
            files += sorted(glob.glob(os.path.join(t, "*.rp")))
        elif os.path.isfile(t):
            files.append(t)
    if not files:
        print("没有找到 .rp 文件")
        return 1

    node_cmd, env = find_node()
    if node_cmd is None:
        print("警告: 找不到 node 运行时, 二进制容器将无法解析")

    rows = []
    for f in files:
        size = os.path.getsize(f)
        if is_zip_rp(f):
            info = analyze_zip(f)
        elif node_cmd:
            info = analyze_binary(f, node_cmd, env, args.repo)
        else:
            info = {"format": "binary", "error": "无 node 运行时"}
        info["file"] = os.path.basename(f)
        info["path"] = f
        info["size_mb"] = round(size / 1048576.0, 2)
        rows.append(info)
        print("analyzed: %s (%.2f MB)" % (info["file"], info["size_mb"]))
    print("")
    print("=" * 78)
    print("案例对照表")
    print("=" * 78)
    hdr = ("文件", "体积MB", "格式", "页", "母版", "状态", "元件", "交互")
    print(hdr)
    print("-" * 78)
    for r in rows:
        if r.get("error"):
            print("%-26s %7s  ERROR: %s" % (r["file"][:26], r["size_mb"], r["error"]))
            continue
        print("%-26s %7s %-22s %4s %5s %5s %6s %6s" % (
              r["file"][:26], r["size_mb"], str(r.get("format"))[:22],
              str(r.get("pages")), str(r.get("masters")),
              str(r.get("panel_states")), str(r.get("widgets")),
              str(r.get("interactions"))))
    print("=" * 78)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=2)
        print("报告已写入: %s" % args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
