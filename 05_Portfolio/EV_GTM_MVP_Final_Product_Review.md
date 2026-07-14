# EV GTM Strategy Platform MVP — 最终产品审查（Final Product Review）

> 评审视角：① 汽车行业 GTM 战略负责人 ② B2B SaaS 产品经理 ③ 企业级产品 UX 设计师
> 评审对象：修改后的 MVP（呈现层大幅重构后的版本）
> 评审方式：逐文件阅读理解（`app.py`、`ev_gtm/ui/components.py`、`ev_gtm/ui/state.py` 等），未改动任何代码；已做语法校验（py_compile 通过）。
> 核心问题：**它现在像一个真实汽车企业内部的 GTM 决策工具，还是仍像一个数据分析 Dashboard？**

---

## 0. 总判定（Verdict）

**结论：已经通过"GTM 决策工具"的门槛，可以作为高质量求职作品集展示。**

修改版把上一轮审计的全部 P0/P1 建议都落了地：首屏定位锚点、方法论透明、结论先行的推荐卡、参数化的公司能力输入、提案结论卡、统一设计系统。当下的产品**第一眼是"决策工作台"，不是"BI 看板"**。

剩余问题均为**轻量打磨项**，无阻塞性缺陷。下面按你的 6 个问题逐项给结论与证据。

---

## 1. 产品定位是否清晰？

**判定：清晰。** 用户第一眼即可回答"解决什么问题 / 服务谁 / 为何优于普通报告"。

证据（修改版真实代码）：
- 首屏 `render_product_hero()`（`components.py:151-169`）给出 eyebrow **"EV Market Entry Decision Support"** + 标题 + 副标题 **"A decision engine for EV market entry strategy"** + 四阶段旅程条（Where→What→How→Proposal）。一句话讲清"是什么"。
- 服务谁：框架与文案指向市场进入/战略团队；`render_section_header` 的 copy（如 `app.py:69` "Prioritize market entry opportunities using a transparent five-dimension scoring framework"）暗示使用者是做进入决策的人。
- 为何优于普通报告：两层"超分析报告"的资产现在**可见**——
  1. `render_methodology()`（`components.py:203-218`）把评分权重（规模25%/成长25%/购买力15%/基建15%/竞争20%）直接展示，证明"可解释、非黑盒"；
  2. `render_market_recommendation()`（`components.py:225-249`）的 "Recommended Market / Why this market / Decision Evidence" 卡，证明"每个结论都带证据"。

**仍可加强（非阻塞）**：hero 与 section copy 是英文，而守卫提示/警告仍是中文（如 `app.py:135` "请先在 Where to Play 中选择目标城市"）。**语言不一致会削弱"真实内部工具"的完成度感**——见第 6 部分"必须改"。

---

## 2. 四阶段决策链是否符合真实汽车企业 GTM 流程？

**判定：结构符合，颗粒度符合 MVP 定位。** 这条链路（市场优先级 → 产品契合 → 渠道模式 → 上会提案）正是真实车企 Sales/Channel Strategy 团队做新市场进入的标准思考顺序。

- **Where to Play（市场优先级）**：真实团队先定"打哪些城市/区域"，本阶段用五维评分排序，符合。
- **What to Sell（产品契合）**：真实团队会问"这款车适不适合这个市场"，本阶段做 Price/User/Usage/Competitive 四维契合，符合。
- **How to Win（渠道模式）**：真实团队据品牌阶段/资本/运营能力选直营/经销商/代理/混合，本阶段 `CompanyCapability` 参数化驱动（`app.py:188-191` 明确写出"同一市场不同公司会得到不同渠道"），**非常贴合真实决策**。
- **GTM Proposal（上会提案）**：真实团队最终产出一页纸建议，本阶段有 Executive Summary + 7 节 Markdown（`proposal_generator.py`），结构接近真实 GTM 文档。

**与真实团队的本质差异（属 MVP 边界，应在面试中主动说明，而非掩盖）**：
- 真实团队做**情景规划 / What-if / 敏感性分析**；本工具是单路径确定性（一次一条链）。
- 真实团队看**市场组合（核心/机会/观察分层）**；本工具只给 Top-1 城市。
- 真实渠道决策含**网络密度、单店投资、本地伙伴**；本工具 `channel_data` 是每品牌代表性案例（`channel_strategy.py:124` 已自陈非完整网络）。
- 真实提案含**投资强度、销量目标、KPI、时间表**；本工具是 3 段通用行动模板（`proposal_generator.py:19-37`）。

> 这些"不像"之处，恰恰是 Framework 已明确定义的"未来版本"边界（`EV_GTM_Framework.md:49-56`）。作品集叙事应是："我把 GTM 决策的前半段逻辑完整产品化了，并刻意标注了数据缺口与范围边界"——这比假装全做完更专业。

---

## 3. UI 信息层级

### 3.1 是否先给战略结论，再展示数据证据？
**判定：是，且做得到位。** 每一阶段都遵循"结论卡 → 分解/证据 → 原始表"的顺序：

| 阶段 | 结论先行证据 | 证据/原始数据位置 |
|---|---|---|
| Where to Play | `render_market_recommendation` 卡（推荐城市 + Why + Evidence 四宫格，`components.py:225-249`） | 其下才是 Score Decomposition + 排名表 + 柱图（`app.py:101-121`） |
| What to Sell | 3 个 `st.metric`（Fit/Confidence/Coverage）+ Positioning 陈述（`app.py:147-151`） | 其下才是 Decomposition + 表 + 图（`app.py:152-165`） |
| How to Win | Recommended/Alternative Channel 两个 metric（`app.py:254-263`） | 其下才是 Rationale/Store Role/Cases |
| GTM Proposal | `render_executive_summary` 四宫格（市场/产品/渠道/置信度，`components.py:265-281`） | 其下才是完整 Markdown |

这正是一个决策工具（而非看板）应有的层级：**先看"所以呢"，再看"凭什么"**。

### 3.2 是否还存在 Dashboard 感？
**判定：残留，但已弱化为"合理的证据附录"，不构成误判。**
- 残留点：每个阶段结论卡下方仍挂着**完整排名表 + 柱图**（`app.py:106-121,158-165`）。第一眼已不会误认，但表格较大，仍带"看板尾巴"。
- 建议（见第 6 部分）：把这两张"排名证据"表收进 `expander`（默认收起），让结论卡始终是视觉主角。这是把"决策感"再推一档的最低成本动作。

### 3.3 哪些页面需要调整？
- **Where to Play**：结论卡已好；仅需把"Market Ranking Evidence"表默认折叠。
- **What to Sell**：同上加折叠；`DIMENSION_REASONS` 目前是通用英文短句（`components.py:15-21`，如 "Large addressable automotive market"），可改成**引用实际维度分数**（如 "Growth Potential 82.3 — 最强维度"），让"Why"更具体。轻量增强。
- **How to Win**：已好。可加一行"因 capability 变化导致渠道切换"的提示横幅（已有 `decision_reasons`，只需前置一句话）。
- **GTM Proposal**：Executive Summary 已到位，无需大改。

---

## 4. GTM 专业度：相比真实战略团队工具，还缺什么？

> 以下均为"可选增强"，**不建议在 MVP 作品集阶段补齐**；正确做法是面试中主动说明这是范围边界。

- **竞争颗粒度**：当前仅 `competitor_presence`（品牌数）+ `competitor_density`（高/中/低）。真实工具要具体竞品车型、价格带、份额、门店数（Engine 2 的 `data_gaps` 已诚实声明缺这些）。
- **价格与吸收率**：缺价格带销量分布、成交价、金融渗透；Price Fit 仅用中位数（`product_market_fit.py:64-94`）。
- **市场组合视角**：缺"核心/机会/观察"分层，只有 Top-1。
- **进入节奏与资源**：缺投资强度、单店模型、人员、时间表、KPI/目标（行动计划是 3 段通用模板）。
- **情景对比**：无法"同产品比两城市"或"同城市比两产品"，决策单路径。

**已经超过普通分析报告的专业点（作品集要放大）**：
1. **可解释性内建**：每个分数带 `evidence + confidence + data_gaps`（`results.py`）。
2. **诚实的数据治理**：全链路 `is_estimated` / `data_year`，置信度随数据质量降级（`market_ranking.py:98`），显式 Data Gaps。
3. **方法论透明 + 可配置**：权重在 `config/*.json`，Framework 冻结、跨库质检 22/22 PASS。
4. **决策参数化**：Company Capability 改写渠道建议（`channel_strategy.py:93-106`）。
5. **防脏数据架构**：级联状态重置（`state.py:22-46`）。

> 一句话：它的专业度**不在数据深度**（数据是 MVP 模拟层），而在**方法论透明度 + 解释纪律 + 工程化严谨**。

---

## 5. Demo 展示设计（面试 5 分钟）

**核心叙事线（一句话贯穿全场）**：
> "这不是一个画图工具，而是把'去哪打、卖什么、怎么赢'的 GTM 决策逻辑，变成了一个可解释、可参数化、可复现的产品。"

| 时间 | 页面 | 展示 | 讲的故事 | 重点 |
|---|---|---|---|---|
| 0:00–0:40 | Where to Play（首屏） | Hero "EV Market Entry Decision Support" + 四阶段旅程 + Data Foundation 卡 | "先亮身份：这是决策引擎，不是看板；数据底座经过跨库质检" | **定位 + 可信度** |
| 0:40–1:40 | Where to Play（结论卡） | 选一座 tier-1 城市 → "Recommended Market / Why this market / Decision Evidence" 卡 | "排名不是黑盒：结论先给，证据紧跟，且标注数据缺口" | **可解释性（最能证明"不是看板"的页面）** |
| 1:40–2:40 | What to Sell | 该城市车型契合排名 → #1 车型 → Fit/Confidence/Coverage + Positioning | "推荐随目标市场自适应，并诚实说清还缺什么数据" | **市场自适应** |
| 2:40–3:50 | How to Win | **故意改一次公司能力**（如 growth 初创 / low capital）→ Run → 渠道建议当场变化 | "同一产品，换我的禀赋，渠道建议就变——这就是 GTM 决策的弹性" | **参数化（全场最有力证据）** |
| 3:50–4:40 | GTM Proposal | Executive Summary 四宫格 → 完整 7 节 → Download | "一键把整条链变成可上会的提案" | **端到端产出** |
| 4:40–5:00 | 收尾 | 回到方法论/数据治理，点一句"逻辑、权重、数据都可配置复现" | "价值是决策逻辑被产品化，不是图表好看" | **产品化定位** |

**最能证明"这是 GTM 工具"的两个页面（按说服力排序）**：
1. **How to Win**：改 capability → 渠道建议变化。这直接证明"决策逻辑被参数化"，是数据分析工具做不到的。
2. **Where to Play 的 Recommended Market 卡**：结论先行 + 证据 + 缺口标注，一眼区别于看板。

**Demo 必胜细节**：
- 在 How to Win **当场改输入让结果变**——比任何截图都有说服力。
- 主动点开一处 `Data Gaps` / `data_warnings`，说"我保留缺口透明，而不是假装数据完美"——专业感拉满。
- 不炫图表数量，炫"每个结论都能追到证据"。

---

## 6. 最终优化建议

### 必须改（影响专业完成度，成本极低）
1. **语言一致性**：UI 目前英文为主（hero/methodology/卡片），但守卫提示与警告是中文（如 `app.py:135,179,291`）。**混用会显得"没做完"**。二选一统一：
   - 面向全球 EV / 外资车企 → 全英文；
   - 面向中国车企战略岗 → 全中文（含 hero、methodology、卡片文案）。
   - 这是唯一会"一眼减分"的问题，建议优先处理。

### 建议改（提升决策感，仍轻量）
2. **排名证据表默认折叠**：把 Where/What 阶段的 "Market/Product Fit Evidence" 表与柱图收进 `expander`（默认收起），让结论卡始终是视觉主角，进一步消除"看板尾巴"（`app.py:106-121,158-165`）。
3. **"Why this market" 引用真实维度分**：`DIMENSION_REASONS`（`components.py:15-21`）当前是通用短句，改为引用实际 top 维度分数（如 "Growth Potential 82.3 — 最强驱动"），让理由更可信。
4. **能力变更提示横幅**：在 How to Win 渠道结果上方加一行"因 capital=low，渠道由 Dealer 切换为 Hybrid"的迷你提示（理由数据已有，只需前置一句话）。
5. **导航软门禁（可选）**：未满足前置时灰显/禁用后续阶段 radio（`app.py:42`），而非进空页再 info 提示。体验更顺，但当前守卫已可用，非必须。

### 不要改（MVP 阶段不必要，且偏离作品集目标）
- **不要加** ROI 模拟、What-if/情景对比、外部数据接入、用户权限、数据库——`EV_GTM_Framework.md:49-56` 已列为未来版本。
- **不要现在替换真实数据**：当前模拟底座是刻意设计的"可替换占位层"，叙事应强调"架构可接真实数据"。
- **不要新增引擎/页面**：会稀释"决策逻辑产品化"焦点。
- **不要为了"更全"而堆字段**：专业度靠解释纪律，不靠数据量。

---

## 附：本次审查未改动任何代码；已对 `app.py` 与 `ev_gtm/ui/components.py` 做语法校验（py_compile 通过）。
