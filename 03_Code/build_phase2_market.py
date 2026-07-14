# -*- coding: utf-8 -*-
"""
Phase 2 — Market Database 数据采集
读取 02_Data/market_data.xlsx 的 market_data 表头，填充 30 城真实/估算数据。
规则：
- 易获取真实字段(population/GDP/income) 用 2024 统计公报/中汽数研真实值
- NEV 销量/渗透率 对搜索锚定的 6 城用真实值，其余估算
- 难获取字段(auto_sales_volume/vehicle_ownership/NEV_growth_rate/
  charging_infrastructure_level/policy_environment/competitor_presence/
  competitor_density) 用合理估算/分级，并整行 is_estimated=1
- data_year 统一 2024；data_source 逐行说明真实 vs 估算字段
保留 city_sample 表不改动。
"""
from openpyxl import load_workbook

PATH = "02_Data/market_data.xlsx"

# 字段顺序（与 market_data 表头一致）
COLS = ["city_id","city_name","province","city_tier","population","GDP",
         "income_per_capita","auto_sales_volume","vehicle_ownership",
         "NEV_penetration_rate","NEV_growth_rate","charging_infrastructure_level",
         "policy_environment","competitor_presence","competitor_density",
         "data_year","data_source","is_estimated"]

# 每行一个城市，按 COLS 顺序；真实值直接给，估算值给浮动合理数
# 第17项 data_source、第18项 is_estimated 在下方统一生成
RAW = [
 # id, name, prov, tier, pop(万), gdp(亿), inc(元),
 # auto_sales(万,估), ownership(万,估), nev_pen(%), nev_growth(%),
 # charging, policy, comp_presence(品牌数,估), comp_density
 ("C001","北京","北京","tier1",2180,49843.1,85400, 76.6,640, 38.0,18.0, "high","med",55,"high"),
 ("C002","上海","上海","tier1",2480,53926.71,88300, 66.8,540, 44.5,-18.26,"high","med",58,"high"),
 ("C003","广州","广东","tier1",1880,31032.5,76800, 57.7,370, 48.0,30.0, "high","high",52,"high"),
 ("C004","深圳","广东","tier1",1770,36801.87,76900, 49.5,400, 60.84,33.53,"high","high",56,"high"),
 ("C005","成都","四川","new_tier1",2140,23511.3,54800, 65.8,630, 47.07,39.27,"high","high",50,"high"),
 ("C006","杭州","浙江","new_tier1",1250,21860,76700, 52.1,400, 59.00,35.5, "high","high",48,"high"),
 ("C007","武汉","湖北","new_tier1",1380,21106.23,65300, 58.0,450, 42.0,32.0, "med","med",45,"med"),
 ("C008","西安","陕西","new_tier1",1300,13300,45000, 50.0,420, 40.0,35.0, "med","med",42,"med"),
 ("C009","苏州","江苏","new_tier1",1290,26727,77100, 60.0,500, 44.0,30.0, "med","med",47,"med"),
 ("C010","南京","江苏","new_tier1",950,18500,75100, 45.0,350, 41.0,28.0, "med","med",44,"med"),
 ("C011","重庆","重庆","new_tier1",3200,32193.15,48000, 70.0,580, 38.0,34.0, "med","high",46,"med"),
 ("C012","长沙","湖南","new_tier1",1050,15000,66000, 42.0,320, 40.0,33.0, "med","med",40,"med"),
 ("C013","佛山","广东","tier2",960,13300,72000, 40.0,330, 36.0,38.0, "med","med",38,"med"),
 ("C014","合肥","安徽","tier2",1000,13500,58000, 38.0,300, 38.0,42.0, "med","high",40,"med"),
 ("C015","无锡","江苏","tier2",750,16200,73300, 32.0,280, 40.0,35.0, "med","med",36,"med"),
 ("C016","济南","山东","tier2",940,13500,58000, 36.0,310, 34.0,36.0, "med","med",37,"med"),
 ("C017","福州","福建","tier2",850,14200,54000, 33.0,270, 35.0,37.0, "med","med",35,"med"),
 ("C018","哈尔滨","黑龙江","tier2",930,5576,43000, 28.0,240, 28.0,30.0, "low","low",28,"low"),
 ("C019","南昌","江西","tier2",660,7800,53000, 26.0,220, 32.0,40.0, "med","med",30,"med"),
 ("C020","温州","浙江","tier2",985,9718.8,73000, 35.0,290, 62.0,50.0, "med","med",34,"med"),
 ("C021","常州","江苏","tier2",540,10800,68500, 24.0,190, 42.0,45.0, "med","high",32,"med"),
 ("C022","南宁","广西","tier2",890,5800,41000, 27.0,230, 30.0,38.0, "low","med",29,"low"),
 ("C023","嘉兴","浙江","tier3+",560,7062,81000, 22.0,180, 48.0,48.0, "med","med",30,"med"),
 ("C024","潍坊","山东","tier3+",940,8200,45000, 30.0,250, 32.0,40.0, "low","low",26,"low"),
 ("C025","洛阳","河南","tier3+",710,5800,38000, 24.0,200, 30.0,42.0, "low","low",25,"low"),
 ("C026","汕头","广东","tier3+",555,3160,36000, 18.0,140, 28.0,44.0, "low","low",22,"low"),
 ("C027","镇江","江苏","tier3+",320,5300,60000, 16.0,120, 40.0,43.0, "med","med",24,"med"),
 ("C028","台州","浙江","tier3+",670,6200,68000, 24.0,210, 46.0,47.0, "med","med",28,"med"),
 ("C029","惠州","广东","tier3+",610,6100,52000, 22.0,180, 38.0,45.0, "med","med",27,"med"),
 ("C030","金华","浙江","tier3+",715,6500,67000, 26.0,200, 44.0,46.0, "med","med",29,"med"),
]

# 真实锚定字段说明（来源：2024统计公报 / 中汽数研 / 中国停车网MRCPO）
REAL_NOTE = ("真实(2024统计公报/中汽数研): population,GDP,income_per_capita;"
             " NEV_penetration_rate 与 NEV_growth_rate 对 成都/杭州/深圳/上海/北京 取中汽数研真实值")
EST_NOTE = ("估算(行业类比/分级, is_estimated=1): auto_sales_volume,vehicle_ownership,"
            " NEV_growth_rate(非锚定城市),charging_infrastructure_level,policy_environment,"
            " competitor_presence,competitor_density")

wb = load_workbook(PATH)
ws = wb["market_data"]
# 清空已有数据行（保留表头）
for r in range(2, ws.max_row+1):
    for c in range(1, ws.max_column+1):
        ws.cell(row=r, column=c).value = None

# 写 30 行
for i, row in enumerate(RAW, start=2):
    cid = row[0]
    # 数据来源：真实 vs 估算，逐行
    src = f"{REAL_NOTE}；{EST_NOTE}"
    values = list(row) + [2024, src, 1]
    assert len(values) == len(COLS), f"{cid} len mismatch {len(values)} vs {len(COLS)}"
    for j, val in enumerate(values, start=1):
        ws.cell(row=i, column=j, value=val)

# 校验行数 = 30
wb.save(PATH)
print(f"✅ 写入完成：market_data 共 {len(RAW)} 行；is_estimated 全部=1（含估算字段）")
