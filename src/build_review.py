# -*- coding: utf-8 -*-
"""把题库 JSON + 知识点/计划/真题数据注入模板，生成单文件 HTML。

用法: python build_review.py
输入: review_template.html, questions.json, content_plan.py, content_kp.py, content_real.py
输出: C语言期末复习攻略.html
"""
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from content_kp import KP          # noqa: E402
from content_plan import PLAN, PLAN_LONG  # noqa: E402
from content_real import REAL      # noqa: E402

PLANS = [
    {"id": "short", "name": "短期 · 7 天", "days": PLAN},
    {"id": "long", "name": "长期 · 3 周", "days": PLAN_LONG},
]

OUT = os.environ.get("REVIEW_OUT") or os.path.join(HERE, "C语言期末复习攻略.html")
_DEFAULT_COPY = r"B:\Claude code Desktop\CQUT大一上试卷\程序设计及实践（C语言）\C语言期末复习攻略.html"
COPY_TO = os.environ.get(
    "REVIEW_COPY_TO",
    _DEFAULT_COPY if os.path.isdir(os.path.dirname(_DEFAULT_COPY)) else "",
).strip()


def safe_json(obj):
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    # 防止内容里出现 </script> 提前闭合
    return s.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def main():
    tpl = open(os.path.join(HERE, "review_template.html"), encoding="utf-8").read()
    with open(os.path.join(HERE, "questions.json"), encoding="utf-8") as fh:
        questions = json.load(fh)

    # 统计每个知识点出题数，给知识点页补充「模拟卷出现 N 次」
    counts = {}
    for q in questions:
        counts[q["kp"]] = counts.get(q["kp"], 0) + 1

    html = (tpl
            .replace("__QUESTIONS__", safe_json(questions))
            .replace("__REAL__", safe_json(REAL))
            .replace("__PLANS__", safe_json(PLANS))
            .replace("__KP__", safe_json(KP)))
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("生成", OUT, "%.0f KB" % (os.path.getsize(OUT) / 1024), "题目", len(questions), "题")
    print("知识点分布：")
    for k, v in sorted(counts.items(), key=lambda x: -x[1]):
        print("  %-16s %d" % (k, v))
    if not COPY_TO:
        return
    try:
        os.makedirs(os.path.dirname(COPY_TO), exist_ok=True)
        shutil.copyfile(OUT, COPY_TO)
        for extra in ("code_runner.py", "启动编译器.bat", "编译器说明.txt"):
            src = os.path.join(HERE, extra)
            if os.path.exists(src):
                shutil.copyfile(src, os.path.join(os.path.dirname(COPY_TO), extra))
        print("已复制到", COPY_TO, "（含编译器服务与启动脚本）")
    except Exception as e:  # noqa: BLE001
        print("复制失败（不影响主文件）：", e)


if __name__ == "__main__":
    main()
