# Market Database — Quality Check Report

- 检查时间：自动化脚本 (`qc_phase2_market.py`)
- 数据行数：**30** （要求 30）
- 估算行占比：30/30 = 100% （含估算字段，已标 is_estimated=1）
- 真实锚定：NEV渗透率(成都/杭州/深圳)、NEV增长率(上海/深圳/成都/杭州)取中汽数研真实值

## 五维评分输入完整性（Engine 1）
- **Market Size**：✅ 全部城市可用
- **Growth Potential**：✅ 全部城市可用
- **Consumer Affordability**：✅ 全部城市可用
- **Infrastructure Readiness**：✅ 全部城市可用
- **Competition Advantage**：✅ 全部城市可用

## 校验结论
✅ **PASS** — 所有检查通过，Market Database 可进入 Engine 1 计算。

## 枚举分布
- city_tier: {'tier1': 4, 'new_tier1': 8, 'tier2': 10, 'tier3+': 8}
- charging_infrastructure_level: {'high': 6, 'med': 19, 'low': 5}
- policy_environment: {'med': 19, 'high': 7, 'low': 4}
- competitor_density: {'high': 6, 'med': 19, 'low': 5}