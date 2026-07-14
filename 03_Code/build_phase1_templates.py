# -*- coding: utf-8 -*-
"""
EV GTM Strategy Platform — Phase 1: Data Structure Confirmation (v2)
基于用户确认的三项调整，重新生成 02_Data/ 下的四个 Excel 结构文件。

调整：
- Market：30 城改为 tier1×4 + new_tier1×8 + tier2×10 + tier3+×8（按新能源发展阶段分层）
- Product：18 款，矩阵覆盖 BEV/PHEV/EREV × 价格带 × SUV/Sedan × 品牌类型
- Channel：12 个品牌，按真实市场分布（dealer 主导 / direct 高端新势力 / hybrid 少数 / agent 极少）
- Data Dictionary 新增 Enums sheet（冻结枚举值清单）
"""

import os
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from collections import Counter

OUT_DIR = Path(__file__).resolve().parents[1] / "02_Data"
os.makedirs(OUT_DIR, exist_ok=True)

# ---------- 样式 ----------
HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(bold=True, size=14, color="1F4E79")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def style_header(ws, row=1, ncols=None):
    ncols = ncols or ws.max_column
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = BORDER


def write_table(ws, headers, rows, start_row=1, wrap_cols=None):
    wrap_cols = wrap_cols or set()
    for j, h in enumerate(headers, start=1):
        ws.cell(row=start_row, column=j, value=h)
    style_header(ws, row=start_row, ncols=len(headers))
    for i, row in enumerate(rows, start=start_row + 1):
        for j, val in enumerate(row, start=1):
            cell = ws.cell(row=i, column=j, value=val)
            cell.border = BORDER
            cell.alignment = Alignment(wrap_text=(j - 1) in wrap_cols, vertical="top")
    for j, h in enumerate(headers, start=1):
        width = 42 if (j - 1) in wrap_cols else max(12, min(40, len(str(h)) + 4))
        ws.column_dimensions[get_column_letter(j)].width = width
    ws.freeze_panes = ws.cell(row=start_row + 1, column=1)


# =====================================================================
# 1) data_dictionary.xlsx
# =====================================================================
DICT_COLS = ["字段 (Field)", "中文名", "类型", "枚举/单位", "用途", "数据来源建议", "获取难度", "对应引擎"]

market_fields = [
    ["city_id", "城市ID", "string(PK)", "如 C001", "主键，唯一标识", "自建编码", "易", "通用"],
    ["city_name", "城市名称", "string", "文本", "城市标识", "—", "易", "通用"],
    ["province", "省份", "string", "文本", "省份标识", "—", "易", "通用"],
    ["city_tier", "城市层级", "enum", "tier1/new_tier1/tier2/tier3+", "分层抽样、渠道匹配", "第一财经新一线城市榜", "易", "E1/E3"],
    ["population", "常住人口", "int", "万人", "Market Size 因子", "统计局/各市统计公报", "易", "E1"],
    ["GDP", "地区生产总值", "float", "亿元", "经济体量、购买力支撑", "统计局/统计年鉴", "易", "E1"],
    ["income_per_capita", "人均可支配收入", "float", "元", "Affordability 因子", "统计局", "易", "E1"],
    ["auto_sales_volume", "汽车年销量", "int", "万辆", "Market Size 核心", "中汽协/乘联会/上险量", "中", "E1"],
    ["vehicle_ownership", "汽车保有量", "int", "万辆", "市场成熟度", "公安部交管局/各市统计", "中", "E1"],
    ["NEV_penetration_rate", "新能源渗透率", "float", "% (0-100)", "成长基线", "乘联会/交强险上险数据", "中", "E1"],
    ["NEV_growth_rate", "新能源增长率", "float", "%", "Growth Potential 核心", "乘联会同比测算", "中", "E1"],
    ["charging_infrastructure_level", "充电基建水平", "enum", "high/med/low (或桩车比)", "Infrastructure Readiness", "中国充电联盟(EVCIPA)", "中", "E1"],
    ["policy_environment", "政策环境友好度", "enum/score", "high/med/low 或 0-5", "限购/补贴/路权", "地方政府公告(人工标注)", "难(标注)", "E1"],
    ["competitor_presence", "竞品进入情况", "int", "已进入品牌数", "Competition 反向", "品牌官网/地图POI", "中", "E1"],
    ["competitor_density", "竞争密度", "float/enum", "门店数 或 high/med/low", "Competition Advantage 反向", "地图POI计数/人工估算", "难(估算)", "E1"],
    ["data_year", "数据年份", "int", "如 2024", "元数据追溯", "—", "易", "通用"],
    ["data_source", "数据来源", "string", "文本", "元数据追溯", "—", "易", "通用"],
    ["is_estimated", "是否估算", "int", "0/1", "元数据(1=估算/分级替代)", "—", "易", "通用"],
]

product_fields = [
    ["product_id", "车型ID", "string(PK)", "如 P001", "主键", "自建编码", "易", "通用"],
    ["product_name", "车型名称", "string", "文本", "标识", "官网/懂车帝/汽车之家", "易", "通用"],
    ["brand", "品牌", "string", "文本", "标识/跨表键", "官网", "易", "通用"],
    ["brand_type", "品牌类型", "enum", "新势力/自主传统/合资/外资", "矩阵抽样、泛化验证", "人工分类", "易", "E2/E3"],
    ["price_range", "价格区间", "string", "如 15-25万", "展示/矩阵分层", "官网指导价", "易", "E2"],
    ["price_min", "最低价", "float", "万元", "Price Fit 计算", "官网指导价拆解", "易", "E2"],
    ["price_max", "最高价", "float", "万元", "Price Fit 计算", "官网指导价拆解", "易", "E2"],
    ["vehicle_segment", "车型类别", "enum", "SUV/Sedan/MPV", "Usage Fit", "官网/汽车之家", "易", "E2"],
    ["powertrain", "动力形式", "enum", "BEV/PHEV/EREV", "基建匹配", "官网参数", "易", "E2"],
    ["range_km", "续航里程", "int", "km (CLTC)", "使用场景匹配", "官网/工信部参数", "易", "E2"],
    ["charging_type", "补能方式", "enum", "fast_charge/battery_swap", "使用场景", "官网参数", "易", "E2"],
    ["positioning", "产品定位", "enum", "premium_technology/mainstream_value/family_practical", "驱动 E3 渠道推荐", "人工标注(依卖点归类)", "中(标注)", "E2/E3"],
    ["target_persona", "目标人群", "string", "文本", "User Fit", "官网营销资料+人工归纳", "中(标注)", "E2"],
    ["core_selling_points", "核心卖点", "string", "文本", "Competitive Fit 差异化", "官网/评测", "中(标注)", "E2"],
    ["competitors", "主要竞品", "string", "逗号分隔品牌/车型", "Competitive Fit", "汽车之家对比/评测", "中", "E2"],
    ["lifecycle_stage", "生命周期", "enum", "Launch/Growth/Mature", "GTM 建议", "上市时间+销量趋势(人工)", "中(标注)", "E2"],
    ["data_year", "数据年份", "int", "如 2024", "元数据追溯", "—", "易", "通用"],
    ["data_source", "数据来源", "string", "文本", "元数据追溯", "—", "易", "通用"],
    ["is_estimated", "是否估算", "int", "0/1", "元数据追溯", "—", "易", "通用"],
]

channel_fields = [
    ["case_id", "案例ID", "string(PK)", "如 CH001", "主键", "自建编码", "易", "通用"],
    ["brand", "品牌", "string", "文本", "标识/跨表键", "官网/公开报道", "易", "通用"],
    ["brand_type", "品牌类型", "enum", "新势力/自主传统/合资/外资", "交叉分析", "人工分类", "易", "E3"],
    ["channel_model", "渠道模式", "enum", "direct_sales/dealer/agent/hybrid", "E3 核心标签", "公开报道/年报/行业分析", "中(标注)", "E3"],
    ["store_type", "门店类型", "enum", "experience_center/delivery_center/dealership", "渠道角色设计", "官网门店体系/报道", "中", "E3"],
    ["city_type", "适用城市层级", "enum", "tier1/new_tier1/tier2/tier3+", "分层匹配", "门店分布归纳", "中", "E3"],
    ["product_positioning", "对应产品定位", "enum", "premium_technology/mainstream_value/family_practical", "规则匹配键", "人工标注", "中(标注)", "E3"],
    ["applicable_scenario", "适用场景", "string", "文本", "何时推荐该模式", "行业分析归纳", "难(标注)", "E3"],
    ["notes", "补充说明", "string", "文本", "混合模式细节等", "—", "易", "通用"],
    ["data_year", "数据年份", "int", "如 2024", "元数据追溯", "—", "易", "通用"],
    ["data_source", "数据来源", "string", "文本", "元数据追溯", "—", "易", "通用"],
    ["is_estimated", "是否估算", "int", "0/1", "元数据追溯", "—", "易", "通用"],
]

# 冻结枚举值清单（Phase 5 质检依据）
ENUM_COLS = ["字段", "枚举值(代码)", "中文说明", "适用库"]
enums = [
    ["city_tier / city_type", "tier1", "一线", "Market/Channel"],
    ["city_tier / city_type", "new_tier1", "新一线", "Market/Channel"],
    ["city_tier / city_type", "tier2", "二线", "Market/Channel"],
    ["city_tier / city_type", "tier3+", "三线及以下", "Market/Channel"],
    ["vehicle_segment", "SUV", "SUV", "Product"],
    ["vehicle_segment", "Sedan", "轿车", "Product"],
    ["vehicle_segment", "MPV", "MPV", "Product"],
    ["powertrain", "BEV", "纯电动", "Product"],
    ["powertrain", "PHEV", "插电混动", "Product"],
    ["powertrain", "EREV", "增程电动", "Product"],
    ["charging_type", "fast_charge", "快充", "Product"],
    ["charging_type", "battery_swap", "换电", "Product"],
    ["positioning / product_positioning", "premium_technology", "高端科技", "Product/Channel"],
    ["positioning / product_positioning", "mainstream_value", "主流性价比", "Product/Channel"],
    ["positioning / product_positioning", "family_practical", "家庭实用", "Product/Channel"],
    ["channel_model", "direct_sales", "直营", "Channel"],
    ["channel_model", "dealer", "经销商", "Channel"],
    ["channel_model", "agent", "代理", "Channel"],
    ["channel_model", "hybrid", "混合(直营+授权/经销商)", "Channel"],
    ["store_type", "experience_center", "体验中心", "Channel"],
    ["store_type", "delivery_center", "交付中心", "Channel"],
    ["store_type", "dealership", "经销门店", "Channel"],
    ["lifecycle_stage", "Launch", "导入期", "Product"],
    ["lifecycle_stage", "Growth", "成长期", "Product"],
    ["lifecycle_stage", "Mature", "成熟期", "Product"],
    ["charging_infrastructure_level", "high/med/low", "基建高/中/低", "Market"],
    ["policy_environment", "high/med/low", "政策友好高/中/低", "Market"],
    ["brand_type", "新势力/自主传统/合资/外资", "品牌四类", "Product/Channel"],
    ["price_range(参考分层)", "10-15万 / 15-25万 / 25万+", "价格带三档", "Product(抽样)"],
]

wb = Workbook()
ws = wb.active
ws.title = "README"
readme_lines = [
    ("EV GTM Strategy Platform — Data Dictionary (v2)", "title"),
    ("Phase 1 交付物：三库字段定义 + 抽样清单 + 冻结枚举。本文件只描述“结构”，不含真实业务数据。", "normal"),
    ("", "normal"),
    ("通用约定", "h"),
    ("1. 字段名用英文，对齐 01_Framework/EV_GTM_Framework.md。", "normal"),
    ("2. 每张表统一含元字段：data_year / data_source / is_estimated(0/1)。", "normal"),
    ("3. 枚举值已冻结（见 Enums sheet），Phase 5 质检会校验合法性。", "normal"),
    ("4. is_estimated=1 表示字段为估算/分级替代值，须在 data_source 注明方法。", "normal"),
    ("", "normal"),
    ("MVP 数据规模（用户确认 v2）", "h"),
    ("- Market：30 城 = tier1×4 + new_tier1×8 + tier2×10 + tier3+×8（按新能源发展阶段分层）", "normal"),
    ("- Product：18 款，矩阵覆盖 BEV/PHEV/EREV × 价格带 × SUV/Sedan × 品牌类型", "normal"),
    ("- Channel：12 品牌，按真实市场分布（dealer 主导 / direct 高端新势力 / hybrid 少数 / agent 极少）", "normal"),
    ("", "normal"),
    ("三张字段表", "h"),
    ("- Market_Fields：18 字段，支撑 Engine 1 五维评分。", "normal"),
    ("- Product_Fields：19 字段，支撑 Engine 2 产品-市场匹配。", "normal"),
    ("- Channel_Fields：12 字段，支撑 Engine 3 渠道推荐规则表。", "normal"),
    ("", "normal"),
    ("下一步：结构确认后进入 Phase 2-4 逐库填充真实数据。", "normal"),
]
for i, (text, kind) in enumerate(readme_lines, start=1):
    cell = ws.cell(row=i, column=1, value=text)
    if kind == "title":
        cell.font = TITLE_FONT
    elif kind == "h":
        cell.font = Font(bold=True, size=12, color="1F4E79")
    else:
        cell.font = Font(size=11)
ws.column_dimensions["A"].width = 110

ws = wb.create_sheet("Market_Fields")
write_table(ws, DICT_COLS, market_fields, wrap_cols={4, 5, 6})
ws = wb.create_sheet("Product_Fields")
write_table(ws, DICT_COLS, product_fields, wrap_cols={4, 5, 6})
ws = wb.create_sheet("Channel_Fields")
write_table(ws, DICT_COLS, channel_fields, wrap_cols={4, 5, 6})
ws = wb.create_sheet("Enums")
write_table(ws, ENUM_COLS, enums, wrap_cols={2, 3})

dict_path = os.path.join(OUT_DIR, "data_dictionary.xlsx")
wb.save(dict_path)
print("saved:", dict_path)

# =====================================================================
# 2) market_data.xlsx
# =====================================================================
market_headers = [f[0] for f in market_fields]
cities = [
    ("C001", "北京", "北京", "tier1"),
    ("C002", "上海", "上海", "tier1"),
    ("C003", "广州", "广东", "tier1"),
    ("C004", "深圳", "广东", "tier1"),
    ("C005", "成都", "四川", "new_tier1"),
    ("C006", "杭州", "浙江", "new_tier1"),
    ("C007", "武汉", "湖北", "new_tier1"),
    ("C008", "西安", "陕西", "new_tier1"),
    ("C009", "苏州", "江苏", "new_tier1"),
    ("C010", "南京", "江苏", "new_tier1"),
    ("C011", "重庆", "重庆", "new_tier1"),
    ("C012", "长沙", "湖南", "new_tier1"),
    ("C013", "佛山", "广东", "tier2"),
    ("C014", "合肥", "安徽", "tier2"),
    ("C015", "无锡", "江苏", "tier2"),
    ("C016", "济南", "山东", "tier2"),
    ("C017", "福州", "福建", "tier2"),
    ("C018", "哈尔滨", "黑龙江", "tier2"),
    ("C019", "南昌", "江西", "tier2"),
    ("C020", "温州", "浙江", "tier2"),
    ("C021", "常州", "江苏", "tier2"),
    ("C022", "南宁", "广西", "tier2"),
    ("C023", "嘉兴", "浙江", "tier3+"),
    ("C024", "潍坊", "山东", "tier3+"),
    ("C025", "洛阳", "河南", "tier3+"),
    ("C026", "汕头", "广东", "tier3+"),
    ("C027", "镇江", "江苏", "tier3+"),
    ("C028", "台州", "浙江", "tier3+"),
    ("C029", "惠州", "广东", "tier3+"),
    ("C030", "金华", "浙江", "tier3+"),
]
wb = Workbook()
ws = wb.active
ws.title = "market_data"
write_table(ws, market_headers, [])
ws2 = wb.create_sheet("city_sample")
write_table(ws2, ["city_id", "city_name", "province", "city_tier"], cities)
tier_cnt = Counter(c[3] for c in cities)
r = len(cities) + 3
ws2.cell(row=r, column=1, value="分层统计:").font = Font(bold=True); r += 1
for t, n in tier_cnt.items():
    ws2.cell(row=r, column=1, value=t); ws2.cell(row=r, column=2, value=n); r += 1
ws2.cell(row=r, column=1, value="合计").font = Font(bold=True)
ws2.cell(row=r, column=2, value=len(cities)).font = Font(bold=True)
path = os.path.join(OUT_DIR, "market_data.xlsx")
wb.save(path)
print("saved:", path, "cities:", len(cities), dict(tier_cnt))

# =====================================================================
# 3) product_data.xlsx
# =====================================================================
product_headers = [f[0] for f in product_fields]
models = [
    ("比亚迪 海鸥", "比亚迪", "自主传统", "10-15万", "Sedan", "BEV", "mainstream_value"),
    ("比亚迪 秦PLUS DM-i", "比亚迪", "自主传统", "10-15万", "Sedan", "PHEV", "mainstream_value"),
    ("哪吒 AYA", "哪吒", "新势力", "10-15万", "SUV", "BEV", "mainstream_value"),
    ("比亚迪 元PLUS", "比亚迪", "自主传统", "15-25万", "SUV", "BEV", "mainstream_value"),
    ("广汽埃安 AION Y", "广汽埃安", "自主传统", "15-25万", "SUV", "BEV", "mainstream_value"),
    ("大众 ID.3", "大众", "合资", "15-25万", "Sedan", "BEV", "mainstream_value"),
    ("小鹏 G6", "小鹏", "新势力", "15-25万", "SUV", "BEV", "premium_technology"),
    ("深蓝 S7", "深蓝", "新势力", "15-25万", "SUV", "EREV", "mainstream_value"),
    ("零跑 C11", "零跑", "新势力", "15-25万", "SUV", "EREV", "mainstream_value"),
    ("比亚迪 宋PLUS DM-i", "比亚迪", "自主传统", "15-25万", "SUV", "PHEV", "mainstream_value"),
    ("特斯拉 Model 3", "特斯拉", "外资", "25万+", "Sedan", "BEV", "premium_technology"),
    ("特斯拉 Model Y", "特斯拉", "外资", "25万+", "SUV", "BEV", "premium_technology"),
    ("蔚来 ET5", "蔚来", "新势力", "25万+", "Sedan", "BEV", "premium_technology"),
    ("蔚来 ES6", "蔚来", "新势力", "25万+", "SUV", "BEV", "premium_technology"),
    ("小米 SU7", "小米", "新势力", "25万+", "Sedan", "BEV", "premium_technology"),
    ("理想 L7", "理想", "新势力", "25万+", "SUV", "EREV", "family_practical"),
    ("问界 M7", "问界", "新势力", "25万+", "SUV", "EREV", "family_practical"),
    ("比亚迪 唐DM-i", "比亚迪", "自主传统", "25万+", "SUV", "PHEV", "family_practical"),
]
wb = Workbook()
ws = wb.active
ws.title = "product_data"
write_table(ws, product_headers, [])
ws2 = wb.create_sheet("model_sample")
write_table(ws2, ["product_name", "brand", "brand_type", "price_range", "vehicle_segment", "powertrain", "positioning"], models)
pt_cnt = Counter(m[5] for m in models)
seg_cnt = Counter(m[4] for m in models)
bt_cnt = Counter(m[2] for m in models)
pr_cnt = Counter(m[3] for m in models)
r = len(models) + 3
ws2.cell(row=r, column=1, value="覆盖度统计:").font = Font(bold=True); r += 1
for label, cnt in [("价格带 price_range", pr_cnt), ("动力 powertrain", pt_cnt), ("品类 segment", seg_cnt), ("品牌类型 brand_type", bt_cnt)]:
    ws2.cell(row=r, column=1, value=label).font = Font(bold=True); r += 1
    for k, v in cnt.items():
        ws2.cell(row=r, column=1, value=k); ws2.cell(row=r, column=2, value=v); r += 1
    r += 1
ws2.cell(row=r, column=1, value="合计车型").font = Font(bold=True)
ws2.cell(row=r, column=2, value=len(models)).font = Font(bold=True)
path = os.path.join(OUT_DIR, "product_data.xlsx")
wb.save(path)
print("saved:", path, "models:", len(models),
      "| powertrain", dict(pt_cnt), "| segment", dict(seg_cnt), "| brand_type", dict(bt_cnt))

# =====================================================================
# 4) channel_data.xlsx
# =====================================================================
channel_headers = [f[0] for f in channel_fields]
brands = [
    ("比亚迪", "自主传统", "dealer", "dealership", "全层级", "mainstream_value", "庞大经销商网络为主"),
    ("广汽埃安", "自主传统", "dealer", "dealership(+体验店)", "全层级", "mainstream_value", "经销商为主+部分直营体验"),
    ("吉利", "自主传统", "dealer", "dealership", "全层级", "mainstream_value", "传统经销商体系"),
    ("大众(ID)", "合资", "dealer", "dealership", "tier1/new_tier1", "mainstream_value", "传统经销商体系"),
    ("丰田(bZ)", "合资", "dealer", "dealership", "tier1/new_tier1", "mainstream_value", "传统经销商体系"),
    ("特斯拉", "外资", "direct_sales", "experience+delivery", "tier1/new_tier1", "premium_technology", "高端直营体验+交付分离"),
    ("蔚来", "新势力", "direct_sales", "NIO House+delivery", "tier1/new_tier1", "premium_technology", "直营+NIO House社群运营"),
    ("小鹏", "新势力", "direct_sales", "experience+delivery", "tier1/new_tier1", "premium_technology", "直营为主，逐步引入授权"),
    ("小米", "新势力", "direct_sales", "experience+delivery", "tier1/new_tier1", "premium_technology", "全新直营体系"),
    ("理想", "新势力", "hybrid", "experience+authorized", "tier1/new_tier1/tier2", "family_practical", "直营体验+授权零售中心"),
    ("问界", "新势力", "hybrid", "华为门店+授权交付", "tier1/new_tier1/tier2", "family_practical", "华为智选渠道+赛力斯授权"),
    ("零跑", "新势力", "agent", "代理门店", "tier2/tier3+", "mainstream_value", "代理模式起家，轻资产扩张"),
]
wb = Workbook()
ws = wb.active
ws.title = "channel_data"
write_table(ws, channel_headers, [])
ws2 = wb.create_sheet("brand_sample")
write_table(ws2, ["brand", "brand_type", "channel_model", "store_type", "city_type", "product_positioning", "applicable_scenario"], brands, wrap_cols={3, 6})
cm_cnt = Counter(b[2] for b in brands)
r = len(brands) + 3
ws2.cell(row=r, column=1, value="渠道模式分布(真实市场):").font = Font(bold=True); r += 1
for k, v in cm_cnt.items():
    ws2.cell(row=r, column=1, value=k); ws2.cell(row=r, column=2, value=v); r += 1
ws2.cell(row=r, column=1, value="合计品牌").font = Font(bold=True)
ws2.cell(row=r, column=2, value=len(brands)).font = Font(bold=True)
path = os.path.join(OUT_DIR, "channel_data.xlsx")
wb.save(path)
print("saved:", path, "brands:", len(brands), dict(cm_cnt))

print("Phase 1 (v2) 结构文件生成完成。")
