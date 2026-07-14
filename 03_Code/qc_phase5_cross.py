# -*- coding: utf-8 -*-
"""
Phase 5 — Cross Database Quality Check（只读，不修改任何库结构）
验证三库能否支撑完整 GTM Decision Engine：
  1. Schema Consistency：字段命名/枚举/主键 一致性
  2. Engine Input Validation：E1 五维 / E2 四Fit / E3 四模式
  3. Cross Database Logic：3 组 Product+Market+Channel 组合能否形成
     Where to Play + What to Sell + How to Win
输出：04_Output/cross_database_qc_report.md
"""
from openpyxl import load_workbook
from collections import Counter

MP, PP, CP = "02_Data/market_data.xlsx", "02_Data/product_data.xlsx", "02_Data/channel_data.xlsx"
DP = "02_Data/data_dictionary.xlsx"
OUT = "04_Output/cross_database_qc_report.md"

def load(path, sheet):
    wb = load_workbook(path)
    ws = wb[sheet]
    hdr = [c.value for c in ws[1]]
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        rows.append(dict(zip(hdr, r)))
    return hdr, rows

m_hdr, M = load(MP, "market_data")
p_hdr, P = load(PP, "product_data")
c_hdr, C = load(CP, "channel_data")

# ---- 数据字典：字段表 + 枚举 ----
wd = load_workbook(DP)
def dict_fields(sheet):
    ws = wd[sheet]
    hdr = [c.value for c in ws[1]]
    fi = hdr.index("字段 (Field)")
    return [r[fi] for r in ws.iter_rows(min_row=2, values_only=True) if r[fi]]
M_FIELDS = dict_fields("Market_Fields")
P_FIELDS = dict_fields("Product_Fields")
C_FIELDS = dict_fields("Channel_Fields")

ENUM = {}
for r in wd["Enums"].iter_rows(min_row=2, values_only=True):
    f, v = r[0], r[1]
    if not f or not v:
        continue
    aliases = [a.strip() for a in str(f).replace("(参考分层)", "").split("/")]
    vals = [x.strip() for x in str(v).split("/")]
    for a in aliases:
        ENUM.setdefault(a, set()).update(vals)

issues, passed, total = [], 0, 0
def chk(cond, item, detail=""):
    global passed, total
    total += 1
    tag = "✅ PASS" if cond else "❌ FAIL"
    if cond:
        passed += 1
    else:
        issues.append(f"{item} — {detail}")
    return f"- [{tag}] {item}" + (f"：{detail}" if detail else "")

L = ["# Phase 5 — Cross Database Quality Check Report", ""]
L.append("> 只读校验，未修改任何库结构。目标：验证三库可支撑完整 GTM Decision Engine。")
L.append("")

# ============ 1. Schema Consistency ============
L.append("## 1. Schema Consistency Check")
sec1 = []
# 1a 字段命名
sec1.append(chk(set(m_hdr) == set(M_FIELDS), "Market 字段命名 == data_dictionary.Market_Fields",
              f"缺失 {set(M_FIELDS)-set(m_hdr)} / 多余 {set(m_hdr)-set(M_FIELDS)}" if set(m_hdr)!=set(M_FIELDS) else ""))
sec1.append(chk(set(p_hdr) == set(P_FIELDS), "Product 字段命名 == data_dictionary.Product_Fields",
              f"差异 {set(p_hdr)^set(P_FIELDS)}" if set(p_hdr)!=set(P_FIELDS) else ""))
sec1.append(chk(set(c_hdr) == set(C_FIELDS), "Channel 字段命名 == data_dictionary.Channel_Fields",
              f"差异 {set(c_hdr)^set(C_FIELDS)}" if set(c_hdr)!=set(C_FIELDS) else ""))
# 1b 枚举匹配
def enum_check(hdr, rows, label):
    problems = []
    for f in hdr:
        if f in ENUM:
            actual = set(str(r[f]).strip() for r in rows if r.get(f) is not None and str(r.get(f)).strip()!="")
            bad = actual - ENUM[f]
            if bad:
                problems.append(f"{f} 含非法枚举 {bad}（允许 {sorted(ENUM[f])}）")
    return problems
for hdr, rows, label, fkey in [(m_hdr,M,"Market","M"),(p_hdr,P,"Product","P"),(c_hdr,C,"Channel","C")]:
    probs = enum_check(hdr, rows, label)
    sec1.append(chk(not probs, f"{label} 枚举值完全匹配 Enums", "；".join(probs) if probs else "所有枚举字段取值均在 Enums 集合内"))
# 1c 主键唯一
sec1.append(chk(len([r["city_id"] for r in M])==len(set(r["city_id"] for r in M)),
              "city_id 唯一", f"共 {len(M)} 行"))
sec1.append(chk(len([r["product_id"] for r in P])==len(set(r["product_id"] for r in P)),
              "product_id 唯一", f"共 {len(P)} 行"))
sec1.append(chk(len([r["case_id"] for r in C])==len(set(r["case_id"] for r in C)),
              "case_id 唯一", f"共 {len(C)} 行"))
L += sec1
L.append("")

# ============ 2. Engine Input Validation ============
L.append("## 2. Engine Input Validation")

# Engine 1 — 五维评分
L.append("### Engine 1 — Market Opportunity Ranking（五维评分输入可计算性）")
E1 = {
    "Market Size": ["population","GDP","auto_sales_volume"],
    "Growth Potential": ["NEV_growth_rate","NEV_penetration_rate"],
    "Consumer Affordability": ["income_per_capita","vehicle_ownership"],
    "Infrastructure Readiness": ["charging_infrastructure_level"],
    "Competition Advantage": ["competitor_presence","competitor_density"],
}
e1_lines = []
for dim, fields in E1.items():
    miss = [f for f in fields if f not in m_hdr]
    nulls = [f for f in fields if any(r.get(f) in (None,"") for r in M)]
    ok = not miss and not nulls
    e1_lines.append(chk(ok, f"维度「{dim}」可计算",
                        (f"缺字段 {miss}" if miss else "")+("；空值字段 "+str(nulls) if nulls else "")))
L += e1_lines
e1_all = all("✅" in x for x in e1_lines)
L.append("")

# Engine 2 — 四 Fit
L.append("### Engine 2 — Product-Market Fit（四 Fit 输入可计算性）")
E2 = {
    "Price Fit":         ["price_min","price_max"],                     # + Market.income_per_capita/vehicle_ownership
    "User Fit":         ["target_persona"],                         # + Market.population/income
    "Usage Scenario Fit":["vehicle_segment","range_km","powertrain"],# + Market.city_tier
    "Competitive Fit":   ["competitors"],                            # + Market.competitor_presence/density
}
e2_lines = []
for fit, fields in E2.items():
    miss = [f for f in fields if f not in p_hdr]
    nulls = [f for f in fields if any(r.get(f) in (None,"") for r in P)]
    # 跨库依赖字段（来自 Market）
    xneed = {"Price Fit":["income_per_capita","vehicle_ownership"],
              "Competitive Fit":["competitor_presence","competitor_density"]}.get(fit, [])
    xmiss = [f for f in xneed if f not in m_hdr]
    ok = not miss and not nulls and not xmiss
    det = (f"缺产品字段 {miss}" if miss else "")+("；产品空值 "+str(nulls) if nulls else "")
    if xmiss: det += (("；" if det else "")+f"缺市场依赖字段 {xmiss}")
    if not det: det = "产品字段齐全"+(f"；依赖市场字段 {xneed} 可用" if xneed else "")
    e2_lines.append(chk(ok, f"Fit「{fit}」可计算", det))
L += e2_lines
e2_all = all("✅" in x for x in e2_lines)
L.append("")

# Engine 3 — 四渠道模式
L.append("### Engine 3 — Channel Strategy（四模式覆盖）")
E3 = ["direct_sales","dealer","agent","hybrid"]
cm = Counter(r["channel_model"] for r in C)
miss3 = [m for m in E3 if m not in cm]
e3_line = chk(not miss3, "四渠道模式均有案例支撑",
                (f"缺失 {miss3}" if miss3 else f"direct_sales×{cm['direct_sales']} / dealer×{cm['dealer']} / agent×{cm['agent']} / hybrid×{cm['hybrid']}"))
L.append(e3_line)
e3_all = "✅" in e3_line
L.append("")

# ============ 3. Cross Database Logic ============
L.append("## 3. Cross Database Logic Check（Product + Market + Channel 组合闭环）")
L.append("> 模拟 3 组组合，验证能否形成 **Where to Play + What to Sell + How to Win**。")

def find_product(pos, seg=None, price=None):
    for r in P:
        if r["positioning"]==pos and (seg is None or r["vehicle_segment"]==seg) and (price is None or r["price_range"]==price):
            return r
    return None

def find_city(tier):
    for r in M:
        if r["city_tier"]==tier:
            return r
    return None

def find_channel(pos, tiers):
    return [r for r in C if r["product_positioning"]==pos and r["city_type"] in tiers]

cases = [
    ("案例1：高端新能源 SUV 进入一线城市",
     dict(pos="premium_technology", seg="SUV", tier="tier1", tiers=["tier1","new_tier1"],
          w="一线城市（city_tier=tier1）具备高 NEV 渗透率与高购买力，适合高端产品切入",
          what="premium_technology × SUV（如 蔚来 ES6 / 理想 L7 / 问界 M7）",
          how="premium_technology 在 tier1/new_tier1 的实证渠道：直营体验中心（direct_sales）或直营+授权（hybrid）")),
    ("案例2：15万级新能源车型 进入二线城市",
     dict(pos="mainstream_value", seg=None, price="15-25万", tier="tier2", tiers=["tier2"],
          w="二线城市（city_tier=tier2）是主流性价比产品走量主战场， dealer 网络密度决定覆盖",
          what="mainstream_value × 10-15万/15-25万（如 比亚迪 元PLUS / 宋PLUS DM-i / 秦PLUS）",
          how="mainstream_value 在 tier2 的实证渠道：经销商网络（dealer）")),
    ("案例3：入门级新能源车型 进入下沉市场",
     dict(pos="mainstream_value", seg=None, price="entry (<10万)", tier="tier3+", tiers=["tier3+"],
          w="三线及以下（city_tier=tier3+）价格敏感，入门低价产品靠轻资产渠道下沉",
          what="entry (<10万) × mainstream_value（如 比亚迪 海鸥 / 哪吒 AYA / 埃安 Y）",
          how="下沉市场的实证渠道：代理轻资产（agent，零跑）或经销商（dealer，比亚迪）")),
]

cross_lines = []
for title, k in cases:
    prod = find_product(k["pos"], k["seg"], k.get("price"))
    city = find_city(k["tier"])
    chans = find_channel(k["pos"], k["tiers"])
    ok = prod and city and chans
    cmodes = Counter(r["channel_model"] for r in chans)
    det = (f"Where={city['city_name']}({k['tier']}) ✅；" if city else f"Where 缺失({k['tier']}) ❌；")
    det += (f"What={prod['product_name']} ✅；" if prod else "What 缺失 ❌；")
    det += (f"How={dict(cmodes)} ✅" if chans else "How 无匹配渠道 ❌")
    cross_lines.append(chk(ok, title, det))
    if ok:
        L.append(f"#### {title}")
        L.append(f"- **Where to Play**：{city['city_name']}（{k['tier']}）— {k['w']}")
        L.append(f"- **What to Sell**：{prod['product_name']}（{prod['price_range']}/{prod['vehicle_segment']}/{prod['powertrain']}）— {k['what']}")
        L.append(f"- **How to Win**：匹配渠道案例 {len(chans)} 个 → 推荐模式 {dict(cmodes)} — {k['how']}")
        L.append("")
cross_all = all("✅" in x for x in cross_lines)
L += cross_lines
L.append("")

# ============ 4. Issues & Codex Impact ============
L.append("## 4. 发现问题 & 对 Codex 开发的影响")
if issues:
    L.append(f"共发现 **{len(issues)}** 项问题：")
    for i in issues:
        L.append(f"- {i}")
    L.append("")
    L.append("**对 Codex 开发影响**：上述问题需在进入 MVP 开发前修复（结构/枚举/主键），否则规则引擎会因字段缺失或枚举不匹配而报错。")
else:
    L.append("- 未发现问题。三库 Schema / 枚举 / 主键 完全一致，引擎输入闭环可贯通。")
    L.append("- **对 Codex 开发影响**：无阻塞。可直接基于三库构建 Engine 1/2/3 的规则映射与评分逻辑；建议 Codex 侧按本报告的维度→字段映射实现计算。")
L.append("")

# ============ 5. Conclusion ============
L.append("## 5. 校验结论")
allpass = (passed == total)
L.append(f"- 检查项：**{passed}/{total} PASS**" + ("" if allpass else f"（{len(issues)} 项 FAIL）"))
if allpass:
    L.append("")
    L.append("🧊 **Data Layer Frozen — 数据层冻结确认**")
    L.append("三库（Market 30 城 / Product 18 车型 / Channel 12 品牌）通过全部一致性、引擎输入与跨库逻辑校验，")
    L.append("可作为 Codex MVP Development 的冻结数据底座。后续仅允许在既定 Schema 内增补数据行，不修改字段/枚举结构。")
else:
    L.append("")
    L.append("⚠️ 存在 FAIL 项，数据层**暂不冻结**，需先修复上述问题。")

report = "\n".join(L)
import os
os.makedirs("04_Output", exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(report)
print(report)
print(f"\n报告已保存：{OUT}")
