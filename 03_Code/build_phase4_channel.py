# -*- coding: utf-8 -*-
"""
Phase 4 — Channel Database 数据采集
读取 02_Data/channel_data.xlsx 的 channel_data 表头，填充 12 品牌渠道案例。
规则：
- 真实渠道事实(brand/brand_type/channel_model/store_type 主类) 取车企年报/官网门店体系/公开报道 2024。
- 归一化标注：store_type / city_type / product_positioning 归一到 data_dictionary 冻结枚举；
  city_type 取"代表性层级"，完整覆盖写进 notes。
- applicable_scenario / notes 依行业分析归纳（难获取·人工标注），data_source 逐行说明依据。
- is_estimated=1（每行含人工标注字段），data_year 统一 2024。
- 保留 brand_sample 表不改动。
- 真实市场分布采样：dealer×5 / direct_sales×4 / hybrid×2 / agent×1。
"""
from openpyxl import load_workbook

PATH = "02_Data/channel_data.xlsx"

HEADERS = ["case_id","brand","brand_type","channel_model","store_type",
            "city_type","product_positioning","applicable_scenario","notes",
            "data_year","data_source","is_estimated"]

SRC = ("公开事实(车企年报/官网门店体系/公开报道 2024): brand,brand_type,"
        "channel_model,store_type 主类；人工归一化标注: store_type/city_type/"
        "product_positioning 归一到数据字典枚举，city_type 取代表性层级、完整覆盖见 notes；"
        "applicable_scenario/notes 依行业分析归纳")

def row(cid, brand, btype, cmodel, stype, ctype, ppos, scenario, notes):
    return dict(zip(HEADERS, [cid,brand,btype,cmodel,stype,ctype,ppos,
                              scenario,notes,2024,SRC,1]))

DATA = [
 row("CH001","比亚迪","自主传统","dealer","dealership","tier2","mainstream_value",
      "大众主流市场，经销商网络密度是下沉覆盖与走量的关键","全国全层级经销商网络（门店数千家）；下沉与县域市场以 dealer 为主，部分城市设体验店"),
 row("CH002","广汽埃安","自主传统","dealer","dealership","tier1","mainstream_value",
      "一线/新一线网约车与年轻家庭，dealer 为主+部分体验店","经销商体系为主，广深等一线城市网约车占比高；部分城市设直营/合营体验中心"),
 row("CH003","吉利","自主传统","dealer","dealership","tier2","mainstream_value",
      "二线是传统经销商体系主战场，覆盖最广","庞大传统经销商体系，燃油+新能源并网销售，全层级覆盖"),
 row("CH004","大众(ID)","合资","dealer","dealership","new_tier1","mainstream_value",
      "合资偏好用户集中新一线，依托成熟 dealer 网络","依托燃油车经销商网络销售 ID.纯电系列；合资品牌信任驱动"),
 row("CH005","丰田(bZ)","合资","dealer","dealership","new_tier1","mainstream_value",
      "合资 dealer 体系，稳健但电动化节奏偏慢","一汽/广汽丰田经销商渠道销售 bZ 系列；混动口碑外溢"),
 row("CH006","特斯拉","外资","direct_sales","experience_center","new_tier1","premium_technology",
      "高端直营：体验中心看车+交付中心提车分离，聚焦高线","官网下单+体验中心(experience_center)看车+交付中心(delivery_center)提车；城市覆盖 tier1/new_tier1"),
 row("CH007","蔚来","新势力","direct_sales","experience_center","new_tier1","premium_technology",
      "直营+NIO House 社群运营，高线高端用户黏性","直营体验+ NIO House 社群+交付中心；换电站配套强化服务溢价；tier1/new_tier1"),
 row("CH008","小鹏","新势力","direct_sales","experience_center","new_tier1","premium_technology",
      "直营为主、逐步引入授权，平衡形象与下沉效率","体验中心+交付中心；部分城市试点授权经营以降成本；tier1/new_tier1"),
 row("CH009","小米","新势力","direct_sales","experience_center","new_tier1","premium_technology",
      "全新直营体系，高线首发，人车家生态引流","小米之家+汽车体验店直营；自营交付；tier1/new_tier1 首发"),
 row("CH010","理想","新势力","hybrid","experience_center","tier2","family_practical",
      "直营体验+授权零售中心，向二线下沉扩张","自营体验中心+授权零售中心；家庭用户从 tier1/new_tier1 向 tier2 扩张"),
 row("CH011","问界","新势力","hybrid","experience_center","tier2","family_practical",
      "华为智选渠道+赛力斯授权交付，借华为零售网络快速下沉","华为门店(智选)展示+赛力斯授权交付；依托华为庞大零售网络向 tier2 下沉"),
 row("CH012","零跑","新势力","agent","dealership","tier3+","mainstream_value",
      "代理模式轻资产，主攻二线与下沉市场","代理门店(非传统 franchise dealer)，轻资产扩张；覆盖 tier2/tier3+；以性价比走量"),
]

wb = load_workbook(PATH)
ws = wb["channel_data"]
for r in range(2, ws.max_row+1):
    for c in range(1, ws.max_column+1):
        ws.cell(row=r, column=c).value = None

for i, d in enumerate(DATA, start=2):
    for j, h in enumerate(HEADERS, start=1):
        ws.cell(row=i, column=j, value=d[h])

wb.save(PATH)
print(f"✅ 写入完成：channel_data 共 {len(DATA)} 行；is_estimated 全部=1（含人工标注字段）")
print("   渠道模式分布：dealer×5 / direct_sales×4 / hybrid×2 / agent×1（真实市场分布）")
