# -*- coding: utf-8 -*-
"""给编程题补充：样例输入、样例输出、参考代码（供页面里的编译器用）。幂等。"""
import html
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "questions.json")


def field(text, name):
    for nm in (name, name.replace("输出", "样例").replace("样例样例", "样例")):
        m = re.search(r"【%s】\s*(.*?)(?=\n?【|$)" % nm, text, re.S)
        if m:
            v = m.group(1).strip()
            v = "\n".join(l for l in v.split("\n") if not l.strip().startswith(("（", "说明", "注")))
            if "####" in v:
                v = v.replace("#", " ")
            return v
    return ""


def ref_code(q):
    a = q.get("answerHTML") or ""
    m = re.search(r"<pre><code>(.*?)</code></pre>", a, re.S)
    if m:
        return html.unescape(m.group(1)).strip()
    txt = q.get("answer") or ""
    if "#include" in txt or re.match(r"\s*(int|void|char|float|double)\s+\w+\s*\(", txt):
        return txt.strip()
    return ""


def main():
    qs = json.load(open(PATH, encoding="utf-8"))
    n = 0
    for q in qs:
        if q["type"] != "编程":
            continue
        q["sampleIn"] = field(q["stem"], "输入样例")
        q["sampleOut"] = field(q["stem"], "输出样例")
        q["refCode"] = ref_code(q)
        n += 1
    json.dump(qs, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    have_in = sum(1 for q in qs if q["type"] == "编程" and q.get("sampleIn"))
    have_out = sum(1 for q in qs if q["type"] == "编程" and q.get("sampleOut"))
    have_ref = sum(1 for q in qs if q["type"] == "编程" and q.get("refCode"))
    print("编程题 %d：有样例输入 %d，有样例输出 %d，有参考代码 %d" % (n, have_in, have_out, have_ref))


if __name__ == "__main__":
    main()
