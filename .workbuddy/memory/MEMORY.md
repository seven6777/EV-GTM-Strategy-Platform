# EV_GTM_Strategy_Platform — 长期项目记忆

## 项目定位
新能源汽车 GTM 战略决策平台 MVP。模拟车企 Sales/Channel Strategy 团队的
市场进入决策。Data Research Agent 负责数据底座，Codex MVP Development 负责引擎/前端。

## 🧊 Data Layer Frozen（2026-07-13 用户确认冻结）
三库已建成并通过 Phase 5 跨库质检（22/22 PASS），**数据层冻结**。
- `02_Data/market_data.xlsx`：30 城 × 18 字段（五维评分输入）
- `02_Data/product_data.xlsx`：18 车型 × 19 字段（BEV/PHEV/EREV × 4 价位档 × SUV/Sedan × 品牌类型）
- `02_Data/channel_data.xlsx`：12 品牌 × 12 字段（dealer×5/direct_sales×4/hybrid×2/agent×1）
- `02_Data/data_dictionary.xlsx`：README + Market/Product/Channel 字段表 + `Enums` 冻结枚举表
- `04_Output/`：market/product/channel/cross_database 四份 QC 报告
- 生成脚本均在 `03_Code/`（openpyxl；本地隔离 venv 不纳入部署）

## ⛔ 禁止修改（用户硬约束）
后续**不再修改**：Framework、Schema、Field definitions、Enum definitions。
仅允许在既定 Schema 内**增补数据行**，不增删字段/枚举/表结构。

## 数据真实性约定（贯穿 Phase 2–4）
- 优先公开真实数据（统计公报/车企年报/汽车之家/中汽数研）；难获取字段用分级/估算。
- 全局元字段：data_year（统一 2024）、data_source（逐行区分真实 vs 估算）、is_estimated（含估算字段整行=1）。
- 不制造假精确：估算取整或用 high/med/low 分级，无多余小数。

## 引擎输入映射（供 Codex 开发参考）
- Engine 1 Market Opportunity Ranking ← Market 五维（Size/Growth/Affordability/Infra/Competition）
- Engine 2 Product-Market Fit ← Product（Price/User/Usage/Competitive Fit，跨库依赖 Market.income/ownership/competitor*）
- Engine 3 Channel Strategy ← Channel（direct_sales/dealer/agent/hybrid 四模式）
- Engine 4 GTM Proposal ← 组合 Engine 1+2+3 输出（Where+What+How）
- Company Capability 为运行时输入，不建库。

## 当前阶段
数据层已交付冻结。下一步 = Codex MVP Development（尚未启动，等用户给 spec 或指示）。
