# -*- coding: utf-8 -*-
"""Phase3 — Product Database Quality Check"""
from openpyxl import load_workbook
from collections import Counter

PATH = "02_Data/product_data.xlsx"
OUT  = "04_Output/product_qc_report.md"

wb = load_workbook(PATH)
ws = wb["product_data"]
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
chk(len(rows) == 18, f"行数应为18，实际 {len(rows)}")

# 2. 主键唯一 & 与 model_sample 车型名一致
ids = [r["product_id"] for r in rows]
chk(len(ids) == len(set(ids)), "product_id 不唯一")
cs = wb["model_sample"]
pname_set = set(r["product_name"] for r in rows)
# 仅保留 model_sample 中确实等于产品名的行（过滤覆盖度统计值单元格）
sample_names = [r[0] for r in cs.iter_rows(min_row=2, values_only=True)
                  if r and r[0] and r[0] in pname_set]
chk(pname_set == set(sample_names),
     "product_data 与 model_sample 车型名不一致")

# 3. 空值（19字段全非空）
for r in rows:
    for f in hdr:
        chk(r[f] is not None and str(r[f]).strip() != "",
             f"{r['product_id']} 字段 {f} 为空")

# 4. 枚举合法性
BT = {"新势力","自主传统","合资","外资"}
VS = {"SUV","Sedan","MPV"}
PT = {"BEV","PHEV","EREV"}
CT = {"fast_charge","battery_swap"}
POS = {"premium_technology","mainstream_value","family_practical"}
LIFE = {"Launch","Growth","Mature"}
for r in rows:
    chk(r["brand_type"] in BT, f"{r['product_id']} brand_type 非法")
    chk(r["vehicle_segment"] in VS, f"{r['product_id']} segment 非法")
    chk(r["powertrain"] in PT, f"{r['product_id']} powertrain 非法")
    chk(r["charging_type"] in CT, f"{r['product_id']} charging 非法")
    chk(r["positioning"] in POS, f"{r['product_id']} positioning 非法")
    chk(r["lifecycle_stage"] in LIFE, f"{r['product_id']} lifecycle 非法")
PR = {"entry (<10万)","10-15万","15-25万","25万+"}
for r in rows:
    chk(r["price_range"] in PR, f"{r['product_id']} price_range 非法")

# 5. 数值合理性
for r in rows:
    chk(0 < r["price_min"] < r["price_max"] < 200, f"{r['product_id']} 价格区间异常")
    chk(0 < r["range_km"] <= 1500, f"{r['product_id']} range_km 异常")
    chk(r["is_estimated"] in (0,1), f"{r['product_id']} is_estimated 非法")
    chk(r["data_year"] == 2024, f"{r['product_id']} data_year 非2024")
    chk(r["data_source"] and str(r["data_source"]).strip(), f"{r['product_id']} data_source 空")

# 6. Engine 2 必需字段齐全
e2 = ["price_min","price_max","vehicle_segment","powertrain","positioning",
       "target_persona","core_selling_points","competitors","lifecycle_stage"]
e2_missing = [r["product_id"] for r in rows if any(r[f] in (None,"") for f in e2)]
chk(not e2_missing, f"Engine2 缺字段城市: {e2_missing}")

# 7. 价格档位一致性：price_min<10 必须归属 entry (<10万)
mism = [r["product_id"] for r in rows
        if r["price_min"] < 10 and r["price_range"] != "entry (<10万)"]
chk(not mism, f"低价车型档位错误: {mism} price_min<10 未归属 entry (<10万)")
entry_n = sum(1 for r in rows if r["price_range"] == "entry (<10万)")
entry_models = [r["product_name"] for r in rows if r["price_range"] == "entry (<10万)"]

# 8. 矩阵覆盖度
def cov(field):
    return dict(Counter(r[field] for r in rows))
cov_report = {f: cov(f) for f in ["price_range","brand_type","powertrain","vehicle_segment"]}

est = sum(1 for r in rows if r["is_estimated"] == 1)

# 输出报告
L = ["# Product Database — Quality Check Report", ""]
L.append(f"- 数据行数：**{len(rows)}** （要求 18）")
L.append(f"- 估算行占比：{est}/{len(rows)} = {est/len(rows)*100:.0f}% （含人工标注字段，is_estimated=1）")
L.append("")
L.append("## Engine 2 必需字段完整性")
L.append("✅ 全部 18 车型具备：price_min/max, vehicle_segment, powertrain, positioning, target_persona, core_selling_points, competitors, lifecycle_stage" if not e2_missing else f"❌ 缺失 {e2_missing}")
L.append("")
L.append("## 矩阵覆盖度（18 车型）")
for f, d in cov_report.items():
    L.append(f"- **{f}**: {d}")
L.append("")
L.append("## 价格档位分布")
L.append(f"- 新增 `entry (<10万)` 档已生效：**{entry_n}** 款（{', '.join(entry_models)}）正确归属，price_min/max 存真实值，data_source 标注。")
L.append("- 全档位分布见上方矩阵覆盖度 `price_range`。")
L.append("")
L.append("## 校验结论")
if not issues:
    L.append("✅ **PASS** — 所有检查通过，Product Database 可进入 Engine 2 计算。")
else:
    # 偏差类 issue 不阻断 PASS，仅提示
    blocking = [i for i in issues if not i.startswith("⚠️")]
    if blocking:
        L.append(f"❌ **FAIL** — {len(blocking)} 项阻断问题：")
        for i in blocking:
            L.append(f"  - {i}")
    else:
        L.append("✅ **PASS**（含 1 项提示性偏差，不阻断）：所有硬性检查通过，Product Database 可进入 Engine 2 计算。")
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
