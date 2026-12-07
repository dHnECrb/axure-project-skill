#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""工程摘要: 把 rp-read 的 json 输出压成一页可读的报告。

用法: python inspect_rp.py <read.json>
"""
import argparse
import json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json_path")
    args = ap.parse_args()

    d = json.load(open(args.json_path, encoding="utf-8-sig"))
    c = d.get("counts", {})
    rec = d.get("records", {})

    print("=" * 62)
    print("Axure 工程摘要")
    print("=" * 62)
    print("文件: %s" % d.get("path"))
    print("格式: %s   体积: %s 字节" % (d.get("format"), d.get("bytes")))
    print("")
    print("-- 容器 --")
    print("记录总数 %d / 解析成功 %d / unparseable %d"
          % (rec.get("total", 0), rec.get("parsed", 0), rec.get("unparseable", 0)))
    print("包 %d   悬空引用 %d   problems %d"
          % (c.get("packages", 0), c.get("danglingRefs", 0), len(d.get("problems", []))))
    print("")
    print("-- 内容 --")
    print("页面 %d   母版 %d   元件 %d"
          % (c.get("pages", 0), c.get("masters", 0), c.get("widgets", 0)))
    print("动态面板 %d   面板状态 %d   交互 %d   动作 %d"
          % (c.get("dynamicPanels", 0), c.get("panelStates", 0),
             c.get("interactions", 0), c.get("actions", 0)))
    print("全局变量 %d" % c.get("globalVariables", 0))
    print("")
    print("-- 页面 (站点地图顺序) --")
    for i, p in enumerate(d.get("sitemap", {}).get("pages", []), 1):
        print("  %2d. %s" % (i, p.get("name")))
    print("")
    print("-- 动态面板 --")
    for p in d.get("pages", []):
        for w in p.get("widgets", []):
            if w.get("type") == "DynamicPanel":
                states = [s.get("name") for s in (w.get("panel") or [])]
                print("  %-12s %-14s states=%s"
                      % (p.get("name"), w.get("name"), ", ".join(states)))
    print("")
    print("-- 全局变量 --")
    for v in d.get("globalVariables", []):
        print("  $%-12s = %s" % (v.get("name"), v.get("value")))
    print("")
    if d.get("problems"):
        print("-- problems --")
        for pr in d["problems"]:
            print("  %s" % json.dumps(pr, ensure_ascii=False)[:200])
    print("=" * 62)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
