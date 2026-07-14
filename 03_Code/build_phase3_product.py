# -*- coding: utf-8 -*-
"""
Phase 3 — Product Database 数据采集
读取 02_Data/product_data.xlsx 的 product_data 表头，填充 18 车型矩阵。
规则：
- 真实参数(product_name/brand/brand_type/price_range/price_min/max/
  vehicle_segment/powertrain/range_km/charging_type) 取官网/汽车之家/懂车帝 2024在售。
- 人工标注(positioning/target_persona/core_selling_points/competitors/lifecycle_stage)
  依据营销定位与销量趋势归类，data_source 逐行说明依据。
- is_estimated=1（每行含人工标注字段），data_year 统一 2024。
- 保留 model_sample 表不改动。
- 价格档位：新增 entry (<10万) 档。海鸥/秦PLUS/哪吒AYA 真实指导价<10万，
  price_range 归属 entry (<10万)，price_min/max 存真实值，data_source 标注。
"""
from openpyxl import load_workbook

PATH = "02_Data/product_data.xlsx"

HEADERS = ["product_id","product_name","brand","brand_type","price_range","price_min",
            "price_max","vehicle_segment","powertrain","range_km","charging_type",
            "positioning","target_persona","core_selling_points","competitors",
            "lifecycle_stage","data_year","data_source","is_estimated"]

# 每行为 dict（按 HEADERS 顺序填）
REAL_NOTE = ("真实(官网/汽车之家/懂车帝 2024在售参数): "
              "product_name,brand,brand_type,price_range,price_min,price_max,"
              "vehicle_segment,powertrain,range_km,charging_type")
LABEL_NOTE = ("人工标注(依据营销定位与销量趋势): positioning,target_persona,"
              "core_selling_points,competitors,lifecycle_stage")

def row(pid, name, brand, btype, prange, pmin, pmax, seg, powert, rng,
        charge, pos, persona, selling, comp, life, note_extra=""):
    src = f"{REAL_NOTE}；{LABEL_NOTE}"
    if note_extra:
        src += f"；{note_extra}"
    return dict(zip(HEADERS, [pid,name,brand,btype,prange,pmin,pmax,seg,powert,rng,
                              charge,pos,persona,selling,comp,life,2024,src,1]))

DATA = [
 row("P001","比亚迪 海鸥","比亚迪","自主传统","entry (<10万)",6.98,8.58,"Sedan","BEV",405,
      "fast_charge","mainstream_value",
      "城市通勤代步；年轻首购；女性用户",
      "7万级405km续航；刀片电池安全；e平台3.0小车",
      "五菱缤果,长安Lumin,零跑T03","Mature",
      "真实指导价<10万，price_range归属 entry (<10万) 档"),
 row("P002","比亚迪 秦PLUS DM-i","比亚迪","自主传统","entry (<10万)",7.98,12.58,"Sedan","PHEV",120,
      "fast_charge","mainstream_value",
      "家用首购；网约车/营运；性价比家庭",
      "第五代DM-i亏电油耗约2L级；绿牌免购置税；基盘神车",
      "轩逸,朗逸,卡罗拉,逸动","Mature"),
 row("P003","哪吒 AYA","哪吒","新势力","entry (<10万)",6.57,8.99,"SUV","BEV",401,
      "fast_charge","mainstream_value",
      "预算敏感年轻群体；城市代步",
      "8万内纯电SUV；智能座舱；灵动好开",
      "元UP,比亚迪海鸥,五菱缤果","Growth",
      "真实指导价<10万，price_range归属 entry (<10万) 档"),
 row("P004","比亚迪 元PLUS","比亚迪","自主传统","15-25万",11.98,14.78,"SUV","BEV",510,
      "fast_charge","mainstream_value",
      "年轻家庭；泛户外/露营；全球范用户",
      "刀片电池；外放电；全球纯电SUV销冠",
      "广汽埃安Y,银河E5,欧拉好猫","Mature"),
 row("P005","广汽埃安 AION Y","广汽埃安","自主传统","entry (<10万)",9.98,14.58,"SUV","BEV",610,
      "fast_charge","mainstream_value",
      "年轻家庭；网约车；大空间代步",
      "越级大空间；弹匣电池；年轻人的第一台车",
      "比亚迪元PLUS,哪吒X,缤果PLUS","Mature",
      "真实起售价9.98万<10万（含入门版），price_range归属 entry (<10万) 档；主力区间10-14.58万"),
 row("P006","大众 ID.3","大众","合资","15-25万",12.99,18.09,"Sedan","BEV",450,
      "fast_charge","mainstream_value",
      "合资偏好；城市精致通勤；德系质感用户",
      "德系底盘质感；后驱灵动；合资纯电标杆",
      "比亚迪海豚,元PLUS,极氪X","Growth"),
 row("P007","小鹏 G6","小鹏","新势力","15-25万",19.99,27.69,"SUV","BEV",755,
      "fast_charge","premium_technology",
      "科技尝鲜；智能驾驶偏好；年轻家庭",
      "800V高压快充；XNGP智能驾驶；高性价比科技",
      "特斯拉Model Y,宋PLUS EV,智己LS6","Growth"),
 row("P008","深蓝 S7","深蓝","新势力","15-25万",14.99,21.79,"SUV","EREV",285,
      "fast_charge","mainstream_value",
      "年轻家庭；增程无焦虑；颜值科技",
      "超级增程无续航焦虑；运动颜值；后驱架构",
      "零跑C11,深蓝SL03,宋PLUS DM-i","Growth"),
 row("P009","零跑 C11","零跑","新势力","15-25万",14.88,20.98,"SUV","EREV",300,
      "fast_charge","mainstream_value",
      "极致性价比；大空间家庭；理性用户",
      "15万级增程SUV；堆料大空间；四叶草架构",
      "深蓝S7,哪吒L,宋PLUS DM-i","Growth"),
 row("P010","比亚迪 宋PLUS DM-i","比亚迪","自主传统","15-25万",12.98,17.58,"SUV","PHEV",150,
      "fast_charge","mainstream_value",
      "家用刚需；绿牌刚需；均衡家庭",
      "DM-i超级混动；均衡无短板；销量基盘",
      "银河L7,本田CR-V,丰田RAV4,元PLUS","Mature"),
 row("P011","特斯拉 Model 3","特斯拉","外资","25万+",23.19,33.59,"Sedan","BEV",634,
      "fast_charge","premium_technology",
      "科技精英；品牌溢价偏好；性能控",
      "品牌势能；三电效率；Autopilot",
      "小米SU7,极氪001,蔚来ET5","Mature"),
 row("P012","特斯拉 Model Y","特斯拉","外资","25万+",24.99,35.49,"SUV","BEV",688,
      "fast_charge","premium_technology",
      "中产家庭；科技品牌；空间实用",
      "空间实用；超充网络；品牌标杆",
      "小鹏G6,理想L6,智己LS6","Mature"),
 row("P013","蔚来 ET5","蔚来","新势力","25万+",29.80,35.60,"Sedan","BEV",710,
      "battery_swap","premium_technology",
      "都市精英；设计/服务导向；换电便利",
      "换电+BaaS；设计美学；NOMI服务",
      "特斯拉Model3,小米SU7,极氪007","Mature"),
 row("P014","蔚来 ES6","蔚来","新势力","25万+",33.80,39.60,"SUV","BEV",930,
      "battery_swap","premium_technology",
      "高端家庭；品质服务；换电无忧",
      "换电体系；NT2.0豪华；全场景服务",
      "特斯拉Model Y,理想L7,智己LS7","Mature"),
 row("P015","小米 SU7","小米","新势力","25万+",21.59,29.99,"Sedan","BEV",830,
      "fast_charge","premium_technology",
      "科技发烧友；性能颜值；米粉转化",
      "性能操控；人车家生态；颜值流量",
      "特斯拉Model3,极氪001,蔚来ET5","Growth"),
 row("P016","理想 L7","理想","新势力","25万+",30.18,35.98,"SUV","EREV",225,
      "fast_charge","family_practical",
      "多孩/二胎家庭；舒适大空间；增程无焦虑",
      "增程无焦虑；大六座舒适；冰箱彩电沙发",
      "理想L8,问界M7,比亚迪唐DM-i","Mature"),
 row("P017","问界 M7","问界","新势力","25万+",24.98,32.98,"SUV","EREV",240,
      "fast_charge","family_practical",
      "家庭科技用户；华为生态；商务兼家用",
      "华为智驾ADS；增程长续航；鸿蒙座舱",
      "理想L7,魏牌蓝山,比亚迪唐DM-i","Growth"),
 row("P018","比亚迪 唐DM-i","比亚迪","自主传统","25万+",17.98,26.98,"SUV","PHEV",215,
      "fast_charge","family_practical",
      "多口之家；7座刚需；绿牌均衡",
      "7座大空间；DM-i混动；全能家用SUV",
      "理想L7,问界M7,丰田汉兰达","Mature"),
]

wb = load_workbook(PATH)
ws = wb["product_data"]
for r in range(2, ws.max_row+1):
    for c in range(1, ws.max_column+1):
        ws.cell(row=r, column=c).value = None

for i, d in enumerate(DATA, start=2):
    for j, h in enumerate(HEADERS, start=1):
        ws.cell(row=i, column=j, value=d[h])

wb.save(PATH)
print(f"✅ 写入完成：product_data 共 {len(DATA)} 行；is_estimated 全部=1（含人工标注字段）")
