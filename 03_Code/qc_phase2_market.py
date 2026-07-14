# -*- coding: utf-8 -*-
"""Phase2 — Market Database Quality Check"""
from openpyxl import load_workbook

PATH = "02_Data/market_data.xlsx"
OUT  = "04_Output/market_qc_report.md"

wb = load_workbook(PATH)
ws = wb["market_data"]
hdr = [c.value for c in ws[1]]
rows = []
for r in ws.iter_rows(min_row=2, values_only=True):
    if r[0] is None:
        continue
    rows.append(dict(zip(hdr, r)))

issues = []
def chk(cond, msg):
    if not cond:
        issues.append(msg)

# 1. 行数
chk(len(rows) == 30, f"行数应为30，实际 {len(rows)}")

# 2. 主键唯一 & 匹配 city_sample
ids = [r["city_id"] for r in rows]
chk(len(ids) == len(set(ids)), "city_id 不唯一")
cs = wb["city_sample"]
sample_ids = [r[0] for r in cs.iter_rows(min_row=2, values_only=True)
              if r and r[0] and str(r[0]).startswith("C")]
chk(set(ids) == set(sample_ids), "market_data 与 city_sample 的 city_id 不一致")

# 3. 空值检查（18字段全非空）
for r in rows:
    for f in hdr:
        chk(r[f] is not None and str(r[f]).strip() != "",
             f"{r['city_id']} 字段 {f} 为空")

# 4. 枚举合法性
TIER = {"tier1","new_tier1","tier2","tier3+"}
LVL  = {"high","med","low"}
for r in rows:
    chk(r["city_tier"] in TIER, f"{r['city_id']} city_tier 非法: {r['city_tier']}")
    chk(r["charging_infrastructure_level"] in LVL, f"{r['city_id']} charging 非法")
    chk(r["policy_environment"] in LVL, f"{r['city_id']} policy 非法")
    chk(r["competitor_density"] in LVL, f"{r['city_id']} comp_density 非法")

# 5. 数值合理性
for r in rows:
    chk(0 < r["population"] < 5000, f"{r['city_id']} population 异常")
    chk(0 < r["GDP"] < 60000, f"{r['city_id']} GDP 异常")
    chk(0 < r["income_per_capita"] < 120000, f"{r['city_id']} income 异常")
    chk(0 <= r["NEV_penetration_rate"] <= 100, f"{r['city_id']} nev_pen 超出0-100")
    chk(-50 <= r["NEV_growth_rate"] <= 200, f"{r['city_id']} nev_growth 异常")
    chk(isinstance(r["competitor_presence"], int) and 0 < r["competitor_presence"] < 200,
         f"{r['city_id']} competitor_presence 异常")
    chk(r["is_estimated"] in (0,1), f"{r['city_id']} is_estimated 非法")
    chk(r["data_year"] == 2024, f"{r['city_id']} data_year 非2024: {r['data_year']}")
    chk(r["data_source"] and str(r["data_source"]).strip(), f"{r['city_id']} data_source 空")

# 6. 五维评分输入完整性（每个城市每维至少1个可用输入）
dims = {
 "Market Size": ["population","GDP","auto_sales_volume","vehicle_ownership"],
 "Growth Potential": ["NEV_growth_rate","NEV_penetration_rate"],
 "Consumer Affordability": ["income_per_capita"],
 "Infrastructure Readiness": ["charging_infrastructure_level"],
 "Competition Advantage": ["competitor_presence","competitor_density","policy_environment"],
}
dim_report = {}
for dname, fields in dims.items():
    missing = [r["city_id"] for r in rows if any(r[f] is None for f in fields)]
    dim_report[dname] = (len(missing) == 0, missing)
    chk(len(missing) == 0, f"维度 [{dname}] 缺失城市: {missing}")

est = sum(1 for r in rows if r["is_estimated"] == 1)
# 统计真实锚定字段
real_pen = [r["city_id"] for r in rows if r["city_id"] in ("C004","C005","C006")]  # 真实NEV渗透
real_gr  = [r["city_id"] for r in rows if r["city_id"] in ("C002","C004","C005","C006")]  # 真实NEV增长

# 输出报告
lines = ["# Market Database — Quality Check Report", ""]
lines.append(f"- 检查时间：自动化脚本 (`qc_phase2_market.py`)")
lines.append(f"- 数据行数：**{len(rows)}** （要求 30）")
lines.append(f"- 估算行占比：{est}/{len(rows)} = {est/len(rows)*100:.0f}% （含估算字段，已标 is_estimated=1）")
lines.append(f"- 真实锚定：NEV渗透率(成都/杭州/深圳)、NEV增长率(上海/深圳/成都/杭州)取中汽数研真实值")
lines.append("")
lines.append("## 五维评分输入完整性（Engine 1）")
allok = True
for d, (ok, miss) in dim_report.items():
    allok &= ok
    lines.append(f"- **{d}**：{'✅ 全部城市可用' if ok else '❌ 缺失 '+str(miss)}")
lines.append("")
lines.append("## 校验结论")
if not issues:
    lines.append("✅ **PASS** — 所有检查通过，Market Database 可进入 Engine 1 计算。")
else:
    lines.append(f"❌ **FAIL** — 共 {len(issues)} 项问题：")
    for it in issues:
        lines.append(f"  - {it}")
lines.append("")
lines.append("## 枚举分布")
from collections import Counter
for f in ["city_tier","charging_infrastructure_level","policy_environment","competitor_density"]:
    c = Counter(r[f] for r in rows)
    lines.append(f"- {f}: {dict(c)}")

report = "\n".join(lines)
import os
os.makedirs("04_Output", exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(report)

print(report)
print(f"\n报告已保存：{OUT}")
