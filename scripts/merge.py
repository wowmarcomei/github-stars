"""Apply sum/*.txt classifications onto data/stars.json.

Each line is: index|code|chinese summary
Codes are defined in C below (a* = AI group, o* = everything else).
"""
import json
import glob
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARS = ROOT / "data" / "stars.json"
SUM = ROOT / "data" / "sum"

C = {
    "a1": "AI内容生成应用",
    "a2": "AI聊天客户端",
    "a3": "AI智能体/Agent平台",
    "a4": "RAG/知识库/文档解析",
    "a5": "Agent技能/MCP",
    "a6": "AI编程工具",
    "a7": "AI API代理/网关",
    "a8": "大模型训练/推理/评测",
    "a9": "提示词/AI资源合集",
    "o1": "建站模板/博客主题",
    "o2": "DevOps/云原生/运维",
    "o3": "学习资源/教程",
    "o4": "网络代理/科学上网",
    "o5": "前端/UI组件/框架",
    "o6": "影音/下载/录屏",
    "o7": "效率/笔记/写作",
    "o8": "自托管服务",
    "o9": "Cloudflare/Serverless应用",
    "o10": "桌面/移动/系统工具",
    "o11": "后端/开发库/数据库",
    "o12": "开发者小工具",
    "o13": "数据分析/金融量化",
    "o14": "社交媒体/爬虫采集",
    "o15": "字体",
    "o16": "其他",
}
s = json.load(open(STARS, encoding="utf-8"))
m = {}
for f in glob.glob(str(SUM / "*.txt")):
    for line in open(f, encoding="utf-8"):
        i, c, t = line.rstrip("\n").split("|", 2)
        m[int(i)] = (c, t)
assert len(m) == len(s), (len(m), set(range(len(s))) - set(m))
for i, r in enumerate(s):
    c, t = m[i]
    r["summary"] = t
    r["category"] = C[c]
    r["group"] = "AI" if c[0] == "a" else "其他"
with open(STARS, "w", encoding="utf-8") as out:
    json.dump(s, out, ensure_ascii=False, indent=1)
    out.write("\n")
for k, v in Counter(r["category"] for r in s).most_common():
    print(v, k)
