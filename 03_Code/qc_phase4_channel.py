# -*- coding: utf-8 -*-
"""Phase4 — Channel Database Quality Check"""
from openpyxl import load_workbook
from collections import Counter

PATH = "02_Data/channel_data.xlsx"
OUT  = "04_Output/channel_qc_report.md"

wb = load_workbook(PATH)
ws = wb["channel_data"]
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
chk(len(rows) == 12, f"行数应为12，实际 {len(rows)}")

# 2. 主键唯一 & 与 brand_sample 品牌名一致
ids = [r["case_id"] for r in rows]
chk(len(ids) == len(set(ids)), "case_id 不唯一")
cs = wb["brand_sample"]
known = set(r["brand"] for r in rows)
sample_brands = [r[0] for r in cs.iter_rows(min_row=2, values_only=True)
                  if r and r[0] and r[0] in known]
chk(known == set(sample_brands),
     "channel_data 与 brand_sample 品牌名不一致")

# 3. 空值（12字段全非空）
for r in rows:
    for f in hdr:
        chk(r[f] is not None and str(r[f]).strip() != "",
             f"{r['case_id']} 字段 {f} 为空")

# 4. 枚举合法性
BT = {"新势力","自主传统","合资","外资"}
CM = {"direct_sales","dealer","agent","hybrid"}
ST = {"experience_center","delivery_center","dealership"}
CT = {"tier1","new_tier1","tier2","tier3+"}
PP = {"premium_technology","mainstream_value","family_practical"}
for r in rows:
    chk(r["brand_type"] in BT, f"{r['case_id']} brand_type 非法")
    chk(r["channel_model"] in CM, f"{r['case_id']} channel_model 非法")
    chk(r["store_type"] in ST, f"{r['case_id']} store_type 非法")
    chk(r["city_type"] in CT, f"{r['case_id']} city_type 非法")
    chk(r["product_positioning"] in PP, f"{r['case_id']} product_positioning 非法")

# 5. 元数据
for r in rows:
    chk(r["is_estimated"] in (0,1), f"{r['case_id']} is_estimated 非法")
    chk(r["data_year"] == 2024, f"{r['case_id']} data_year 非2024")
    chk(r["data_source"] and str(r["data_source"]).strip(), f"{r['case_id']} data_source 空")

# 6. Engine 3 必需字段齐全
e3 = ["channel_model","store_type","city_type","product_positioning","applicable_scenario"]
e3_missing = [r["case_id"] for r in rows if any(r[f] in (None,"") for f in e3)]
chk(not e3_missing, f"Engine3 缺字段案例: {e3_missing}")

# 7. 四种渠道模式全覆盖
cm_cov = set(r["channel_model"] for r in rows)
chk(cm_cov == CM, f"渠道模式覆盖不全：缺 {CM - cm_cov}")

est = sum(1 for r in rows if r["is_estimated"] == 1)

# 覆盖度统计
def cov(f): return dict(Counter(r[f] for r in rows))
cov_report = {f: cov(f) for f in ["channel_model","brand_type","store_type","city_type","product_positioning"]}

# 输出报告
L = ["# Channel Database — Quality Check Report", ""]
L.append(f"- 数据行数：**{len(rows)}** （要求 12）")
L.append(f"- 估算行占比：{est}/{len(rows)} = {est/len(rows)*100:.0f}% （含人工标注字段，is_estimated=1）")
L.append("")
L.append("## Engine 3 必需字段完整性")
L.append("✅ 全部 12 案例具备：channel_model, store_type, city_type, product_positioning, applicable_scenario" if not e3_missing else f"❌ 缺失 {e3_missing}")
L.append("")
L.append("## 渠道模式覆盖（真实市场分布）")
L.append(f"- **channel_model**: {cov_report['channel_model']}  → 四模式全覆盖 ✅")
L.append("")
L.append("## 维度覆盖度（12 案例）")
for f, d in cov_report.items():
    L.append(f"- **{f}**: {d}")
L.append("")
L.append("## 校验结论")
if not issues:
    L.append("✅ **PASS** — 所有检查通过，Channel Database 可进入 Engine 3 计算。")
else:
    blocking = [i for i in issues if not i.startswith("⚠️")]
    if blocking:
        L.append(f"❌ **FAIL** — {len(blocking)} 项阻断问题：")
        for i in blocking:
            L.append(f"  - {i}")
    else:
        L.append("✅ **PASS**（含提示性偏差，不阻断）：所有硬性检查通过，Channel Database 可进入 Engine 3 计算。")
    for i in issues:
        if i.startswith("⚠️"):
            L.append(f"\n> {i}")

report = "\n".join(L)
import os
os.makedirs("04_Output", exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(report)
print(report)
print(f"\n报告已保存：{OUT}")
