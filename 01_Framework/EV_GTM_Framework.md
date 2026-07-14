# EV GTM Strategy Platform Framework
## 新能源汽车GTM战略决策平台商业逻辑框架

**Version:** MVP v1.0

**Purpose:**
- Guide data collection (WorkBuddy)
- Guide MVP development (Codex)
- Define business logic for GTM decision engine

---

## 1. Project Overview

### Objective

Build an EV GTM Strategy Decision Platform that simulates how automotive Sales Strategy and Channel Strategy teams evaluate new market expansion opportunities.

1. **Where to Play?** — Which cities/markets should be prioritized?
2. **What to Sell?** — Which vehicle fits the target market?
3. **How to Win?** — Which channel strategy should be adopted?
4. **GTM Proposal Generation** — How to translate analysis into an actionable market entry plan?

### Core Logic

```
Product + Market + Company Capability
              ↓
      GTM Analysis Engine
              ↓
Market Selection / Product Fit / Channel Strategy
              ↓
        GTM Proposal
```

---

## 2. MVP Scope

### Included Modules

| Engine | Purpose | Question |
|---|---|---|
| Engine 1 — Market Opportunity Ranking | Identify high-potential cities | Where should the company enter? |
| Engine 2 — Product-Market Fit | Evaluate whether a vehicle fits a target market | What should the company sell? |
| Engine 3 — Channel Strategy Recommendation | Recommend appropriate sales channel | How should the company win? |
| Engine 4 — GTM Proposal Generation | Generate structured GTM recommendation | — |

### Excluded from MVP (Future Versions)

- Customer acquisition optimization
- Retail network planning
- Sales resource allocation
- ROI simulation
- Scenario simulation
- Enterprise data integration

---

## 3. Input Schema

### 3.1 Product Profile

**Purpose:** Define vehicle characteristics and positioning.

```yaml
product_name:
brand:
price_range:
vehicle_segment:
  - SUV
  - Sedan
  - MPV
powertrain:
  - BEV
  - PHEV
  - EREV
range_km:
charging_type:
  - fast_charge
  - battery_swap
positioning:
  - premium_technology
  - mainstream_value
  - family_practical
target_persona:
core_selling_points:
competitors:
lifecycle_stage:
  - Launch
  - Growth
  - Mature
```

### 3.2 Market Database

**Purpose:** Evaluate city attractiveness.

```yaml
city_name:
province:
city_tier:
population:
GDP:
income_per_capita:
auto_sales_volume:
vehicle_ownership:
NEV_penetration_rate:
NEV_growth_rate:
charging_infrastructure_level:
policy_environment:
competitor_presence:
competitor_density:
```

### 3.3 Company Capability

**Purpose:** Adjust GTM recommendation based on company ability.

```yaml
brand_stage:
  - startup
  - growth
  - mature
channel_capability:
  - low
  - medium
  - high
capital_level:
  - low
  - medium
  - high
direct_operation_capability:
  - low
  - medium
  - high
```

### 3.4 Channel Database

**Purpose:** Provide channel strategy reference.

```yaml
brand:
channel_model:
  - direct_sales
  - dealer
  - agent
  - hybrid
store_type:
  - experience_center
  - delivery_center
  - dealership
city_type:
  - tier1
  - new_tier1
  - tier2
  - tier3+
product_positioning:
  - premium_technology
  - mainstream_value
  - family_practical
applicable_scenario:
```

---

## 4. Analysis Engine

### Engine 1: Market Opportunity Ranking

**Objective:** Rank cities based on GTM attractiveness.

**Input:** Market Database

**Scoring Model:**

```
Market Score =
  Market Size            × 25%
+ Growth Potential        × 25%
+ Consumer Affordability  × 15%
+ Infrastructure Readiness × 15%
+ Competition Advantage   × 20%
```

**Indicators:**

| Indicator | Measure | Logic |
|---|---|---|
| Market Size | Population, auto sales volume | Larger automotive market receives higher score |
| Growth Potential | NEV penetration growth rate | Prioritize growth opportunities rather than only mature markets |
| Consumer Affordability | Income level, vehicle price compatibility | Higher income supports higher-priced EV adoption |
| Infrastructure Readiness | Charging availability | Infrastructure should match powertrain requirements |
| Competition Advantage | Competitor density, price competition intensity | High competition reduces opportunity score |

**Output:**

```yaml
city_score:
city_ranking:
recommended_cities:
```
Note:
Market Opportunity Ranking evaluates market attractiveness independently.
Product-specific compatibility is evaluated in Engine 2.

---

### Engine 2: Product-Market Fit

**Objective:** Evaluate vehicle-market compatibility.

**Input:** Product Profile, Market Profile

**Evaluation Dimensions:**

| Dimension | Question |
|---|---|
| Price Fit | Does customer purchasing power match vehicle price? |
| User Fit | Does target customer match city consumer profile? |
| Usage Scenario Fit | Does vehicle usage scenario match local demand? |
| Competitive Fit | Does vehicle have differentiation against existing competitors? |

**Output:**

```yaml
fit_score:
recommended_market_type:
positioning_statement:
sales_reason:
```

**Example:**
> "Family-oriented EREV SUV fits Chengdu market due to strong SUV demand and household consumption capacity."

---

### Engine 3: Channel Strategy Recommendation

**Objective:** Recommend sales channel model.

**Input:** Product, Market, Company Capability

**Decision Logic:**

| Channel Model | Recommend When |
|---|---|
| Direct Sales | Premium positioning; high brand experience requirement; strong company operation capability; first-tier/new-tier cities |
| Dealer Model | Lower-tier markets; need rapid geographic coverage; strong local dealer resources |
| Agent Model | Need price control; need local market expansion |
| Hybrid Model | Brand requires experience centers; market requires wider coverage |

**Output:**

```yaml
recommended_channel:
decision_reason:
channel_role:
```

**Channel Role Design:**

| Store Type | Role | Function |
|---|---|---|
| Experience Center | Awareness → Test Drive | Brand communication, product experience, customer education |
| Sales Center | Consideration → Purchase | Sales conversion, negotiation, finance solutions |
| Delivery Center | Purchase → Delivery | Vehicle delivery, service connection |

---

### Engine 4: GTM Proposal Generation

**Objective:** Combine previous analysis into final recommendation.

**Output Structure:**

```markdown
# EV GTM Proposal

## 1. Market Recommendation
Target city:
Score:
Key reasons:

## 2. Product Recommendation
Vehicle:
Positioning:
Lifecycle stage:

## 3. Customer Fit Insight (Sales Perspective)
Target customer:
Purchase motivation:

## 4. Channel Strategy
Recommended channel:
Reason:

## 5. GTM Action Plan
Phase 1: Market entry preparation
Phase 2: Channel launch
Phase 3: Growth expansion

## 6. Risk Analysis
Market risk:
Competition risk:
Execution risk:
```

---

## 5. Development Roadmap

### V1 — MVP

**Goal:** Validate GTM decision logic.

**Features:**
- Market Ranking
- Product Fit
- Channel Recommendation
- GTM Report

**Technology:**
- Python
- Pandas
- Streamlit
- Rule-based scoring

### V2

**Add:**
- Customer Strategy
- Retail Network Planning

### V3

**Add:**
- Resource Allocation
- ROI Simulation
- What-if Analysis
- External Data Integration

---

## 6. Data Requirement

### MVP Public Data

**Market Data**

Sources: Government statistics, industry reports, public company information

Required fields: City population, GDP, income, auto sales, NEV penetration, charging infrastructure, competitor presence

**Product Data**

Required fields: Vehicle specifications, price, positioning, target user, competitors

**Channel Data**

Required fields: Brand channel model, store format, applicable scenario

---

## 7. Core Principle

```
Where to Play
      ↓
What to Sell
      ↓
How to Win
      ↓
GTM Proposal
```

The goal is not to replace human strategic judgment.

The goal is to transform automotive GTM decision logic into a structured, explainable, and reusable framework.

---

## Next Steps

- **Step 1（已完成）**：Framework 固定
- **Step 2**：根据本 Framework 设计 WorkBuddy 数据收集 Prompt
- **Step 3**：让 WorkBuddy 建立 `market_data.csv`、`product_data.csv`、`channel_data.csv`
- **Step 4**：把数据交给 Codex 开发 MVP

> 本 Framework 已足够支撑简历项目描述。后续不再扩展商业逻辑，扩展应发生在"数据"和"Demo体验"层面。进入执行阶段。
