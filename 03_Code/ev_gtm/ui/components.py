from html import escape
from typing import Iterable

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components


CHANNEL_LABELS = {
    "direct_sales": "直营模式",
    "dealer": "经销商模式",
    "agent": "代理模式",
    "hybrid": "混合模式",
}

STAGE_LABELS = {
    "Where to Play": "市场选择",
    "What to Sell": "产品匹配",
    "How to Win": "渠道策略",
    "GTM Proposal": "GTM进入方案",
}

TIER_LABELS = {
    "tier1": "一线城市",
    "new_tier1": "新一线城市",
    "tier2": "二线城市",
    "tier3+": "三线及以下城市",
}

LEVEL_LABELS = {"low": "低", "med": "中", "medium": "中", "high": "高"}
BRAND_STAGE_LABELS = {"startup": "起步期", "growth": "成长期", "mature": "成熟期"}
CONFIDENCE_LABELS = {"low": "较低", "medium": "中等", "high": "较高"}
POSITIONING_LABELS = {
    "premium_technology": "高端科技",
    "mainstream_value": "主流价值",
    "family_practical": "家庭实用",
}
CHARGING_TYPE_LABELS = {"fast_charge": "快充", "battery_swap": "换电"}

DIMENSION_LABELS = {
    "Market Size": "市场规模",
    "Growth Potential": "增长潜力",
    "Consumer Affordability": "消费能力",
    "Infrastructure Readiness": "基础设施",
    "Competition Advantage": "竞争优势",
    "Price Fit": "价格匹配",
    "User Fit": "用户匹配",
    "Usage Scenario Fit": "使用场景匹配",
    "Competitive Fit": "竞争匹配",
}

STORE_TYPE_LABELS = {
    "experience_center": "品牌体验中心",
    "sales_center": "销售中心",
    "delivery_center": "交付中心",
    "dealership": "经销商门店",
    "delivery_and_service": "交付与服务中心",
    "agent_store": "代理门店",
    "regional_delivery_center": "区域交付中心",
    "authorized_sales_center": "授权销售中心",
}


def localize_text(value: object) -> str:
    text = str(value)
    replacements = [
        ("Infrastructure Readiness", "基础设施"),
        ("Consumer Affordability", "消费能力"),
        ("Competition Advantage", "竞争优势"),
        ("Growth Potential", "增长潜力"),
        ("Usage Scenario Fit", "使用场景匹配"),
        ("Competitive Fit", "竞争匹配"),
        ("Market Size", "市场规模"),
        ("Price Fit", "价格匹配"),
        ("User Fit", "用户匹配"),
        ("premium_technology", "高端科技"),
        ("mainstream_value", "主流价值"),
        ("family_practical", "家庭实用"),
        ("new_tier1", "新一线城市"),
        ("tier3+", "三线及以下城市"),
        ("tier1", "一线城市"),
        ("tier2", "二线城市"),
        ("battery_swap", "换电"),
        ("fast_charge", "快充"),
        ("direct_sales", "直营模式"),
        ("dealer", "经销商模式"),
        ("agent", "代理模式"),
        ("hybrid", "混合模式"),
        ("阶段=accelerating", "阶段=加速期"),
        ("阶段=emerging", "阶段=导入期"),
        ("阶段=maturing", "阶段=成熟发展期"),
        ("阶段=mature", "阶段=成熟期"),
        ("基建等级 high", "基建等级 高"),
        ("基建等级 medium", "基建等级 中"),
        ("基建等级 low", "基建等级 低"),
        ("充电基础设施等级 high", "充电基础设施等级 高"),
        ("充电基础设施等级 medium", "充电基础设施等级 中"),
        ("充电基础设施等级 low", "充电基础设施等级 低"),
        ("政策环境 high", "政策环境 高"),
        ("政策环境 medium", "政策环境 中"),
        ("政策环境 low", "政策环境 低"),
        ("竞争密度 high", "竞争密度 高"),
        ("竞争密度 medium", "竞争密度 中"),
        ("竞争密度 low", "竞争密度 低"),
        ("为 medium", "为中"),
        ("为 high", "为高"),
        ("为 low", "为低"),
        ("数据年份为 ", "数据年份："),
        ("，需注意时效性", "；结果用于战略方向判断，正式决策需结合最新市场信息复核"),
        ("Market 有", "市场数据有"),
        ("Product 有", "产品数据有"),
        ("Channel 有", "渠道数据有"),
    ]
    for source, target in replacements:
        text = text.replace(source, target)
    return text


def inject_global_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --gtm-navy: #071A2B;
            --gtm-blue: #2E536F;
            --gtm-ink: #233342;
            --gtm-muted: #687786;
            --gtm-line: #DEE5EA;
            --gtm-soft: #F5F7F8;
            --gtm-positive: #2E7D6B;
        }
        .stApp { background: #F5F7FA; color: var(--gtm-ink); }
        .block-container { max-width: 1180px; padding-top: 1.4rem; padding-bottom: 6rem; }
        h1, h2, h3 { color: var(--gtm-navy); letter-spacing: -0.015em; }
        h2 { margin-top: 1.6rem; }
        [data-testid="stAppDeployButton"], [data-testid="stMainMenu"] { display: none; }
        [data-testid="stElementToolbar"] { display: none !important; }
        [data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }
        [data-testid="stSidebar"] * { color: #DDE6ED; }
        [data-testid="stSidebar"] hr { border-color: #294055; }
        [data-testid="stSidebar"] [data-testid="stAlert"] { background: #102E3C; border-color: #285546; }
        [data-testid="stSidebar"] [data-testid="stExpander"] { border-color: #294055; background: transparent; }
        [data-testid="stSidebar"] .stButton > button { background: transparent; border: 0; color: #DDE6ED; justify-content: flex-start; width: 100%; min-height: 2.5rem; padding: 0.3rem 0; font-weight: 650; box-shadow: none; }
        [data-testid="stSidebar"] .stButton > button:hover { color: #FFFFFF; background: transparent; border: 0; }
        .st-key-sidebar_brand { padding: 0.4rem 0 1rem; border-bottom: 1px solid #294055; margin-bottom: 0.85rem; }
        .st-key-sidebar_brand .gtm-sidebar-kicker { color: #7FA596; font-size: 0.68rem; font-weight: 750; letter-spacing: 0.12em; }
        .st-key-sidebar_brand .gtm-sidebar-title { color: #FFFFFF; font-size: 1rem; font-weight: 720; margin-top: 0.35rem; }
        [class*="st-key-nav_active"], [class*="st-key-nav_idle"] { border-radius: 9px; padding: 0.42rem 0.7rem 0.5rem; margin: 0.2rem 0; border: 1px solid transparent; }
        [class*="st-key-nav_active"] { background: #102B42; border-color: #24455F; box-shadow: inset 3px 0 0 var(--gtm-positive); }
        [class*="st-key-nav_idle"]:hover { background: #0C2438; }
        [class*="st-key-nav_active"] [data-testid="stCaptionContainer"] p, [class*="st-key-nav_idle"] [data-testid="stCaptionContainer"] p { color: #8FA2B1; font-size: 0.7rem; margin-top: -0.25rem; padding-left: 0.1rem; }
        .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
            background: var(--gtm-navy); border-color: var(--gtm-navy); color: #FFFFFF; border-radius: 7px;
            min-height: 2.75rem; font-weight: 650; box-shadow: none;
        }
        .stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover {
            background: #15324B; border-color: #15324B; color: #FFFFFF;
        }
        [data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid var(--gtm-line);
            border-radius: 8px;
            padding: 1rem 1.1rem;
            min-height: 108px;
        }
        [data-testid="stMetricLabel"] { color: var(--gtm-muted); }
        [data-testid="stMetricValue"] { color: var(--gtm-navy); }
        [data-testid="stMetricLabel"] p { white-space: normal !important; overflow: visible !important; text-overflow: clip !important; }
        [data-testid="stMetricValue"] { overflow: visible !important; }
        [data-testid="stMetricValue"] > div { white-space: nowrap !important; overflow: visible !important; text-overflow: clip !important; }
        [data-testid="stDataFrame"] { border: 1px solid var(--gtm-line); border-radius: 8px; overflow: hidden; }
        div[data-testid="stForm"] { background: transparent; border: 0; border-radius: 0; padding: 0; }
        [data-baseweb="select"] > div, [data-baseweb="input"] > div, [data-baseweb="textarea"] > div { background: #FFFFFF; border-color: var(--gtm-line); border-radius: 8px; }
        .st-key-legacy_test_title,
        .st-key-legacy_header_market,
        .st-key-legacy_header_product,
        .st-key-legacy_header_channel,
        .st-key-legacy_header_proposal,
        .st-key-legacy_start_contract,
        .st-key-legacy_proposal_contract { display: none !important; height: 0 !important; }
        .st-key-story_workspace_pending,
        .st-key-capability_test_contract { display: none !important; height: 0 !important; overflow: hidden !important; }
        .st-key-story_workspace_active {
            animation: gtm-screen-enter 280ms ease-out both;
        }
        @keyframes gtm-screen-enter {
            from { opacity: 0; transform: translateY(8px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .st-key-opening_screen {
            min-height: calc(100vh - 3rem);
            background: var(--gtm-navy);
            border: 1px solid #17324A;
            border-radius: 22px;
            padding: clamp(3.5rem, 9vh, 7.5rem) clamp(2rem, 7vw, 6.5rem);
            display: flex;
            flex-direction: column;
            justify-content: center;
            box-shadow: 0 28px 70px rgba(7, 26, 43, 0.2);
            overflow: hidden;
            position: relative;
        }
        .st-key-opening_screen::after {
            content: "";
            position: absolute;
            width: 430px;
            height: 430px;
            right: -170px;
            top: -190px;
            border: 1px solid rgba(123, 166, 150, 0.18);
            border-radius: 50%;
            box-shadow: 0 0 0 80px rgba(123, 166, 150, 0.025), 0 0 0 160px rgba(123, 166, 150, 0.018);
            pointer-events: none;
        }
        .st-key-opening_screen .gtm-opening-kicker { color: #7BA696; font-size: 0.74rem; font-weight: 750; letter-spacing: 0.18em; }
        .st-key-opening_screen .gtm-opening-title { color: #FFFFFF; font-size: clamp(2.7rem, 6vw, 5rem); line-height: 1.08; letter-spacing: -0.055em; font-weight: 760; max-width: 900px; margin: 1.25rem 0 1.4rem; }
        .st-key-opening_screen .gtm-opening-cn { color: #DDE6ED; font-size: clamp(1.25rem, 2.3vw, 1.9rem); font-weight: 630; margin-bottom: 1.3rem; }
        .st-key-opening_screen .gtm-opening-copy { color: #AEBCC8; font-size: 1rem; line-height: 1.9; max-width: 660px; margin-bottom: 2.2rem; }
        .st-key-opening_screen .stButton { position: relative; z-index: 1; }
        .st-key-opening_screen .stButton > button {
            width: 190px; min-height: 3.2rem; border-radius: 999px; background: #F6F9FB; color: var(--gtm-navy);
            border: 1px solid #F6F9FB; font-weight: 720; transition: transform 160ms ease, box-shadow 160ms ease;
        }
        .st-key-opening_screen .stButton > button:hover { background: #FFFFFF; color: var(--gtm-navy); transform: translateY(-2px); box-shadow: 0 12px 28px rgba(0,0,0,.18); }
        .gtm-journey-shell { background: rgba(255,255,255,.94); backdrop-filter: blur(16px); border: 1px solid #E1E7EB; border-radius: 14px; padding: 0.9rem 1.1rem; margin-bottom: 3.1rem; box-shadow: 0 10px 32px rgba(7,26,43,.06); position: sticky; top: .7rem; z-index: 50; }
        .gtm-journey-topline { display: flex; align-items: center; justify-content: space-between; margin-bottom: .72rem; }
        .gtm-journey-brand { color: var(--gtm-navy); font-size: .72rem; font-weight: 780; letter-spacing: .13em; }
        .gtm-journey-status { color: var(--gtm-muted); font-size: .72rem; }
        .gtm-progress-track { display: grid; grid-template-columns: repeat(4, 1fr); gap: .55rem; }
        .gtm-progress-step { border-top: 2px solid #D9E1E6; padding-top: .55rem; color: #93A0AA; font-size: .72rem; line-height: 1.35; transition: border-color 180ms ease, color 180ms ease; }
        .gtm-progress-step strong { display: block; color: inherit; font-size: .82rem; margin-bottom: .12rem; }
        .gtm-progress-step.is-complete { color: #597267; border-color: #82A99A; }
        .gtm-progress-step.is-active { color: var(--gtm-navy); border-color: var(--gtm-positive); }
        .st-key-product_hero {
            background: var(--gtm-navy);
            border: 1px solid #17324A;
            border-radius: 16px;
            padding: 3.4rem 3.5rem 3rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 18px 45px rgba(7, 26, 43, 0.14);
        }
        .gtm-eyebrow {
            color: var(--gtm-blue);
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.11em;
            text-transform: uppercase;
            margin-bottom: 0.45rem;
        }
        .st-key-product_hero .gtm-eyebrow { color: #74A696; }
        .gtm-hero-title { color: #FFFFFF; font-size: 2.75rem; font-weight: 760; margin: 0; line-height: 1.16; letter-spacing: -0.035em; max-width: 800px; }
        .gtm-hero-subtitle { color: #B7C4CE; font-size: 1.05rem; line-height: 1.75; margin: 1rem 0 1.8rem; max-width: 760px; }
        .gtm-journey { display: flex; align-items: center; gap: 0.65rem; flex-wrap: wrap; color: #E8EEF3; font-size: 0.88rem; font-weight: 650; }
        .gtm-journey-step { background: #102B42; border: 1px solid #29465E; border-radius: 7px; padding: 0.5rem 0.8rem; }
        .gtm-arrow { color: #8B9AA7; }
        .st-key-landing_cta { margin: -0.15rem 0 2.4rem; }
        .st-key-landing_cta .stButton > button { min-width: 180px; }
        .gtm-card { background: #FFFFFF; border: 1px solid var(--gtm-line); border-radius: 12px; padding: 1.55rem 1.65rem; margin: 0.9rem 0 1.4rem; }
        .gtm-card-title { color: var(--gtm-navy); font-size: 1rem; font-weight: 700; margin-bottom: 0.8rem; }
        .gtm-foundation-grid, .gtm-summary-grid, .gtm-evidence-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0.75rem; }
        .gtm-foundation-item, .gtm-summary-item, .gtm-evidence-item { background: var(--gtm-soft); border-radius: 7px; padding: 0.8rem 0.9rem; }
        .gtm-label { color: var(--gtm-muted); font-size: 0.75rem; margin-bottom: 0.2rem; }
        .gtm-value { color: var(--gtm-navy); font-size: 1.08rem; font-weight: 700; line-height: 1.25; }
        .gtm-quality { color: var(--gtm-positive); font-weight: 700; }
        .gtm-note { color: var(--gtm-muted); font-size: 0.8rem; margin-top: 0.75rem; }
        .gtm-note strong { color: var(--gtm-ink); }
        .gtm-freshness-strip { display: grid; grid-template-columns: 1fr 3fr; gap: 0.75rem; margin-top: 0.8rem; }
        .gtm-freshness-item { border-top: 1px solid var(--gtm-line); padding-top: 0.7rem; color: var(--gtm-muted); font-size: 0.8rem; line-height: 1.55; }
        .gtm-freshness-item strong { color: var(--gtm-ink); }
        .gtm-methodology { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 0.55rem; margin: 0.7rem 0 0.75rem; }
        .gtm-methodology-item { background: #FFFFFF; border-top: 3px solid #6E8798; border-radius: 6px; padding: 0.75rem 0.8rem; box-shadow: 0 0 0 1px var(--gtm-line); }
        .gtm-methodology-name { color: var(--gtm-muted); font-size: 0.75rem; min-height: 1.4rem; }
        .gtm-methodology-weight { color: var(--gtm-navy); font-size: 1.15rem; font-weight: 700; }
        .gtm-coverage-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.75rem; }
        .gtm-coverage-item { background: var(--gtm-soft); border-radius: 7px; padding: 1rem; min-height: 150px; }
        .gtm-coverage-title { color: var(--gtm-navy); font-size: 0.9rem; font-weight: 700; margin-bottom: 0.5rem; }
        .gtm-coverage-copy { color: var(--gtm-ink); font-size: 0.82rem; line-height: 1.65; }
        .gtm-coverage-context { color: var(--gtm-muted); font-size: 0.78rem; line-height: 1.55; margin-top: 0.55rem; }
        .gtm-dimension-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(155px, 1fr)); gap: 0.7rem; margin: 0.65rem 0 0.5rem; }
        .gtm-dimension-card { background: #FFFFFF; border: 1px solid var(--gtm-line); border-radius: 8px; padding: 0.9rem 1rem; min-width: 0; }
        .gtm-dimension-label { color: var(--gtm-muted); font-size: 0.8rem; font-weight: 600; line-height: 1.4; white-space: normal; word-break: keep-all; }
        .gtm-dimension-score { color: var(--gtm-navy); font-size: 1.65rem; font-weight: 720; line-height: 1.2; margin: 0.3rem 0 0.45rem; white-space: nowrap; overflow: visible; }
        .gtm-dimension-confidence { color: var(--gtm-muted); font-size: 0.72rem; margin-bottom: 0.55rem; }
        .gtm-dimension-evidence { border-top: 1px solid var(--gtm-line); padding-top: 0.45rem; color: var(--gtm-muted); font-size: 0.72rem; line-height: 1.5; }
        .gtm-evidence-guide { background: #EEF3F6; border: 1px solid #D8E2E8; border-radius: 8px; padding: 1rem 1.1rem; margin: 0.75rem 0 1rem; }
        .gtm-evidence-definition { color: var(--gtm-ink); font-size: 0.82rem; line-height: 1.6; margin-bottom: 0.7rem; }
        .gtm-evidence-levels { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.6rem; }
        .gtm-evidence-level { background: #FFFFFF; border-radius: 6px; padding: 0.65rem 0.75rem; color: var(--gtm-muted); font-size: 0.76rem; line-height: 1.5; }
        .gtm-evidence-level strong { color: var(--gtm-navy); }
        .gtm-boundary { background: #F4F7F9; border-left: 4px solid var(--gtm-blue); border-radius: 7px; padding: 0.95rem 1.1rem; margin: 0.5rem 0 1rem; }
        .gtm-boundary-title { color: var(--gtm-navy); font-size: 0.88rem; font-weight: 700; margin-bottom: 0.35rem; }
        .gtm-boundary-copy { color: var(--gtm-ink); font-size: 0.82rem; line-height: 1.65; }
        .gtm-feature-section { margin: 2.6rem 0 1rem; }
        .gtm-feature-heading { color: var(--gtm-navy); font-size: 1.4rem; font-weight: 730; letter-spacing: -0.02em; margin-bottom: 0.45rem; }
        .gtm-feature-intro { color: var(--gtm-muted); font-size: 0.88rem; line-height: 1.65; max-width: 760px; }
        .gtm-feature-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.9rem; margin-top: 1.15rem; }
        .gtm-feature-card { background: #FFFFFF; border: 1px solid var(--gtm-line); border-radius: 12px; padding: 1.45rem; min-height: 175px; }
        .gtm-feature-card { transition: transform 160ms ease, box-shadow 160ms ease, border-color 160ms ease; }
        .gtm-feature-card:hover { transform: translateY(-2px); border-color: #C9D5DD; box-shadow: 0 10px 26px rgba(7, 26, 43, 0.08); }
        .gtm-feature-number { color: var(--gtm-positive); font-size: 0.72rem; font-weight: 750; letter-spacing: 0.08em; }
        .gtm-feature-title { color: var(--gtm-navy); font-size: 1.08rem; font-weight: 720; margin: 1.15rem 0 0.15rem; }
        .gtm-feature-en { color: var(--gtm-muted); font-size: 0.76rem; margin-bottom: 0.8rem; }
        .gtm-feature-copy { color: var(--gtm-ink); font-size: 0.86rem; line-height: 1.6; }
        .gtm-framework { background: var(--gtm-navy); border-radius: 12px; padding: 1.7rem 1.8rem; margin: 2rem 0 1.5rem; color: #FFFFFF; }
        .gtm-framework-title { font-size: 1rem; font-weight: 700; margin-bottom: 0.35rem; }
        .gtm-framework-copy { color: #B9C5CF; font-size: 0.82rem; line-height: 1.6; }
        .gtm-framework-flow { display: flex; align-items: center; gap: 0.5rem; margin-top: 1.15rem; flex-wrap: wrap; }
        .gtm-framework-step { border: 1px solid #466078; border-radius: 6px; padding: 0.52rem 0.72rem; color: #F4F7F9; font-size: 0.78rem; font-weight: 600; }
        .gtm-framework-arrow { color: #7E94A7; }
        .gtm-workspace-step { border-top: 1px solid var(--gtm-line); padding-top: 1.15rem; margin: 2rem 0 0.9rem; }
        .gtm-workspace-index { color: var(--gtm-positive); font-size: 0.7rem; font-weight: 750; letter-spacing: 0.08em; }
        .gtm-workspace-title { color: var(--gtm-navy); font-size: 1.12rem; font-weight: 720; margin: 0.2rem 0; }
        .gtm-workspace-copy { color: var(--gtm-muted); font-size: 0.8rem; line-height: 1.55; }
        .gtm-formula { display: grid; grid-template-columns: repeat(5, auto); align-items: center; justify-content: start; gap: 0.55rem; background: #FFFFFF; border: 1px solid var(--gtm-line); border-radius: 10px; padding: 1rem 1.1rem; margin: 0.75rem 0 1.25rem; }
        .gtm-formula-item { background: var(--gtm-soft); border-radius: 6px; padding: 0.55rem 0.75rem; color: var(--gtm-navy); font-size: 0.8rem; font-weight: 650; }
        .gtm-formula-symbol { color: var(--gtm-positive); font-weight: 750; }
        .gtm-product-summary { display: grid; grid-template-columns: 1.15fr 1fr .75fr; gap: 0; margin: 1rem 0 1.4rem; background:#FFFFFF; border:1px solid var(--gtm-line); border-radius:18px; overflow:hidden; box-shadow:0 16px 42px rgba(7,26,43,.07); }
        .gtm-product-visual { min-height: 270px; background: linear-gradient(145deg, #0A2134, #102F46); padding: 1.8rem; display:flex; flex-direction:column; justify-content:space-between; position:relative; overflow:hidden; }
        .gtm-product-visual::after { content:""; width:220px; height:72px; border:2px solid rgba(255,255,255,.16); border-radius:50% 50% 20% 20%; position:absolute; right:-20px; bottom:46px; transform:skewX(-12deg); }
        .gtm-product-visual .gtm-label { color:#86AA9C; }
        .gtm-product-visual .gtm-product-summary-name { color:#FFFFFF; font-size:1.75rem; }
        .gtm-product-visual .gtm-note { color:#AEBCC8; }
        .gtm-product-summary-item { background: #FFFFFF; border-left: 1px solid var(--gtm-line); padding: 1.7rem 1.5rem; display:flex; flex-direction:column; justify-content:center; }
        .gtm-product-summary-name { color: var(--gtm-navy); font-size: 1.25rem; font-weight: 730; }
        .gtm-product-summary-score { color: var(--gtm-navy); font-size: 1.65rem; font-weight: 750; }
        .gtm-product-summary-copy { color: var(--gtm-ink); font-size: 0.8rem; line-height: 1.6; }
        .gtm-command-flow { margin: 2.4rem 0 1.5rem; }
        .gtm-command-flow-heading { color: var(--gtm-navy); font-size: 1.35rem; font-weight: 730; margin-bottom: 0.35rem; }
        .gtm-command-flow-copy { color: var(--gtm-muted); font-size: 0.84rem; margin-bottom: 1rem; }
        [class*="st-key-flow_card"] .stButton > button { width: 100%; min-height: 150px; background: #FFFFFF; border: 1px solid var(--gtm-line); border-radius: 16px; color: var(--gtm-navy); white-space: pre-line; text-align: left; justify-content: flex-start; padding: 1.25rem; font-size: 0.88rem; line-height: 1.75; box-shadow: 0 5px 18px rgba(7, 26, 43, 0.045); transition: transform 160ms ease, box-shadow 160ms ease, border-color 160ms ease; }
        [class*="st-key-flow_card"] .stButton > button:hover { transform: translateY(-2px); background: #FFFFFF; color: var(--gtm-navy); border-color: #BCCBD5; box-shadow: 0 12px 28px rgba(7, 26, 43, 0.09); }
        .gtm-insight-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.9rem; margin-top: 1rem; }
        .gtm-insight-card { background: #FFFFFF; border: 1px solid var(--gtm-line); border-radius: 16px; padding: 1.5rem; min-height: 175px; }
        .gtm-insight-value { color: var(--gtm-navy); font-size: 2.8rem; line-height: 1; font-weight: 770; letter-spacing: -0.04em; }
        .gtm-insight-title { color: var(--gtm-navy); font-size: 0.82rem; font-weight: 700; margin-top: 0.9rem; }
        .gtm-insight-copy { color: var(--gtm-muted); font-size: 0.76rem; line-height: 1.55; margin-top: 0.35rem; }
        [class*="st-key-capability_card"] { background: #FFFFFF; border: 1px solid var(--gtm-line); border-radius: 12px; padding: 0.9rem 0.95rem 0.25rem; min-height: 142px; box-shadow: 0 4px 14px rgba(7, 26, 43, 0.035); }
        [class*="st-key-capability_card"]:hover { border-color: #BFCED8; }
        [class*="st-key-capability_choice"] { background:#FFFFFF; border:1px solid var(--gtm-line); border-radius:16px; padding:1.2rem 1.05rem .85rem; min-height:188px; box-shadow:0 8px 24px rgba(7,26,43,.045); transition:transform 160ms ease, border-color 160ms ease; }
        [class*="st-key-capability_choice"]:hover { transform:translateY(-2px); border-color:#B8C9D3; }
        [class*="st-key-capability_choice"] .gtm-capability-name { color:var(--gtm-navy); font-size:.95rem; font-weight:720; }
        [class*="st-key-capability_choice"] .gtm-capability-copy { color:var(--gtm-muted); font-size:.72rem; line-height:1.5; min-height:2.3rem; margin:.35rem 0 .8rem; }
        [class*="st-key-capability_choice"] [data-testid="stHorizontalBlock"] { gap:.32rem; }
        [class*="st-key-capability_choice"] .stButton > button { min-height:2.15rem; padding:.25rem .4rem; border-radius:7px; background:#F5F7F8; border-color:#E2E8EC; color:#5F6D78; font-size:.72rem; }
        [class*="st-key-capability_choice"] .stButton > button[kind="primary"] { background:var(--gtm-navy); border-color:var(--gtm-navy); color:#FFFFFF; }
        .gtm-channel-result { background:var(--gtm-navy); border-radius:18px; padding:2rem 2.2rem; color:#FFFFFF; margin:1rem 0 1.4rem; box-shadow:0 18px 42px rgba(7,26,43,.14); }
        .gtm-channel-result .gtm-label { color:#83A99A; }
        .gtm-channel-mode { font-size:2rem; font-weight:750; letter-spacing:-.03em; }
        .gtm-channel-meta { color:#B8C5CF; margin-top:.4rem; font-size:.82rem; }
        .gtm-channel-alt { border-left:1px solid #345066; padding-left:1.5rem; }
        [class*="st-key-custom_product_form"] { background: #FFFFFF !important; border: 1px solid var(--gtm-line) !important; border-radius: 14px !important; padding: 1.35rem 1.4rem 0.5rem !important; box-shadow: 0 6px 20px rgba(7, 26, 43, 0.045); }
        [class*="st-key-product_input_mode"] [role="radiogroup"] { gap: 0.55rem; }
        [class*="st-key-product_input_mode"] [role="radio"] { background: #FFFFFF; border: 1px solid var(--gtm-line); border-radius: 8px; padding: 0.55rem 0.75rem; }
        .gtm-appendix { color: var(--gtm-muted); font-size: 0.76rem; letter-spacing: 0.06em; font-weight: 700; margin-top: 0.4rem; }
        .gtm-recommendation { border:0; border-radius:20px; padding:2.2rem 2.4rem; box-shadow:0 18px 45px rgba(7,26,43,.08); }
        .gtm-market-name { color: var(--gtm-navy); font-size: 3.4rem; line-height:1; letter-spacing:-.055em; font-weight: 760; margin: .55rem 0 .65rem; }
        .gtm-market-score { color: var(--gtm-muted); font-size: 0.88rem; margin-bottom: 1rem; }
        .gtm-market-score strong { color: var(--gtm-navy); font-size: 1.25rem; }
        .gtm-strategy-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.75rem; }
        .gtm-strategy-item { background: var(--gtm-soft); border-radius: 7px; padding: 0.9rem; }
        .gtm-strategy-title { color: var(--gtm-navy); font-size: 0.9rem; font-weight: 700; margin-bottom: 0.45rem; }
        .gtm-strategy-title span { display:block; color:var(--gtm-muted); font-size:.65rem; font-weight:560; margin-top:.12rem; }
        .gtm-strategy-line { color: var(--gtm-ink); font-size: 0.82rem; margin: 0.28rem 0; }
        .gtm-check { color: var(--gtm-positive); font-weight: 800; margin-right: 0.35rem; }
        .gtm-section-kicker { color: var(--gtm-blue); font-size: 0.75rem; font-weight: 700; letter-spacing: 0.08em; }
        .gtm-section-title { color: var(--gtm-navy); font-size: clamp(2.25rem, 4.5vw, 3.7rem); line-height:1.08; letter-spacing:-.045em; font-weight: 760; margin: 0.55rem 0 0.7rem; }
        .gtm-section-copy { color: var(--gtm-muted); font-size: 1rem; line-height:1.7; margin-bottom: 2rem; max-width:760px; }
        .gtm-proposal-cover { background:var(--gtm-navy); border-radius:20px; padding:3rem; margin:.8rem 0 1.5rem; box-shadow:0 22px 55px rgba(7,26,43,.16); }
        .gtm-proposal-cover .gtm-eyebrow { color:#79A493; }
        .gtm-proposal-title { color:#FFFFFF; font-size:2rem; font-weight:740; margin:.45rem 0 2.2rem; }
        .gtm-proposal-cover .gtm-summary-grid { gap:0; border-top:1px solid #2D465B; }
        .gtm-proposal-cover .gtm-summary-item { background:transparent; border-radius:0; padding:1.25rem 1rem 0 0; }
        .gtm-proposal-cover .gtm-label { color:#8FA2B1; }
        .gtm-proposal-cover .gtm-value { color:#FFFFFF; font-size:1.25rem; }
        .gtm-proposal-cover .gtm-note { color:#9FB0BD; }
        .gtm-context { background: #EEF3F6; border: 1px solid #D8E2E8; color: var(--gtm-ink); border-radius: 7px; padding: 0.72rem 0.9rem; font-size: 0.88rem; margin-bottom: 1rem; }
        .gtm-compact-header { background: var(--gtm-navy); border: 1px solid #17324A; border-radius: 12px; padding: 1.05rem 1.25rem; margin-bottom: 1.6rem; box-shadow: 0 8px 24px rgba(7, 26, 43, 0.08); }
        .gtm-compact-header strong { color: #FFFFFF; font-size: 1.05rem; }
        .gtm-compact-header span { color: #8FA2B1; font-size: 0.82rem; margin-left: 0.65rem; }
        @media (max-width: 900px) {
            .gtm-foundation-grid, .gtm-summary-grid, .gtm-evidence-grid, .gtm-methodology, .gtm-strategy-grid, .gtm-coverage-grid, .gtm-evidence-levels, .gtm-feature-grid, .gtm-insight-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
            .gtm-freshness-strip { grid-template-columns: 1fr; }
            .gtm-product-summary { grid-template-columns: 1fr 1fr; }
            .gtm-product-visual { grid-column:1 / -1; }
        }
        @media (max-width: 600px) {
            .gtm-coverage-grid, .gtm-evidence-levels, .gtm-feature-grid, .gtm-product-summary, .gtm-insight-grid, .gtm-progress-track { grid-template-columns: 1fr; }
            .gtm-dimension-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
            .st-key-product_hero { padding: 2rem 1.4rem; }
            .gtm-hero-title { font-size: 2rem; }
            .gtm-formula { grid-template-columns: 1fr; }
            .gtm-formula-symbol { text-align: center; }
            .st-key-opening_screen { min-height:calc(100vh - 2rem); border-radius:14px; }
            .gtm-journey-shell { position:static; }
        }

        /* Light Premium Enterprise Theme */
        :root {
            --gtm-navy: #0B1F33;
            --gtm-blue: #334E68;
            --gtm-ink: #1E293B;
            --gtm-muted: #64748B;
            --gtm-line: #E8EDF3;
            --gtm-soft: #F7F9FC;
            --gtm-positive: #0F766E;
            --gtm-accent: #00A6A6;
            --gtm-warning: #B45309;
            --gtm-cyan: #18C7D3;
            --gtm-soft-blue: #5B8DEF;
            --gtm-purple: #8B7CF6;
            --gtm-success: #22C55E;
            --gtm-parallax-y: 0px;
        }
        html { scroll-behavior: smooth; }
        .stApp {
            background:
                radial-gradient(circle at 82% 8%, rgba(24,199,211,.09), transparent 30rem),
                radial-gradient(circle at 12% 42%, rgba(91,141,239,.075), transparent 34rem),
                radial-gradient(circle at 75% 78%, rgba(139,124,246,.045), transparent 28rem),
                linear-gradient(145deg, #F5F7FB, #EEF4FF 48%, #FFFFFF);
        }
        .stApp::before {
            content: "";
            position: fixed;
            z-index: 0;
            width: 34rem;
            height: 34rem;
            right: -12rem;
            top: 18vh;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(24,199,211,.12), rgba(24,199,211,0) 68%);
            transform: translate3d(0, var(--gtm-parallax-y), 0);
            will-change: transform;
            pointer-events: none;
            animation: gtm-ambient-drift 16s ease-in-out infinite alternate;
        }
        @keyframes gtm-ambient-drift {
            from { margin-right: -1.5rem; filter: blur(0); }
            to { margin-right: 2.5rem; filter: blur(5px); }
        }
        .block-container { position: relative; z-index: 1; }
        .st-key-opening_screen {
            color: var(--gtm-ink);
            background:
                linear-gradient(rgba(255,255,255,.88), rgba(255,255,255,.88)),
                repeating-linear-gradient(90deg, transparent 0 79px, rgba(11,31,51,.035) 80px),
                repeating-linear-gradient(0deg, transparent 0 79px, rgba(11,31,51,.028) 80px),
                linear-gradient(135deg, rgba(255,255,255,.98), rgba(241,247,250,.92)),
                #FFFFFF;
            border: 1px solid rgba(11,31,51,.08);
            box-shadow: 0 28px 80px rgba(15,30,60,.09), inset 0 1px 0 rgba(255,255,255,.9);
        }
        .st-key-opening_screen::after {
            border-color: rgba(0,166,166,.12);
            box-shadow: 0 0 0 80px rgba(0,166,166,.022), 0 0 0 160px rgba(11,31,51,.015);
            transform: translate3d(0, calc(var(--gtm-parallax-y) * .72), 0);
            will-change: transform;
        }
        .st-key-opening_screen .gtm-opening-kicker { color: var(--gtm-accent); }
        .st-key-opening_screen .gtm-opening-title { color: var(--gtm-navy); }
        .st-key-opening_screen .gtm-opening-cn { color: #334155; }
        .st-key-opening_screen .gtm-opening-copy { color: var(--gtm-muted); }
        .gtm-opening-layout { display:grid; grid-template-columns:minmax(0,1.25fr) minmax(320px,.75fr); gap:clamp(2.5rem,6vw,6rem); align-items:center; }
        .gtm-opening-title { max-width:760px !important; }
        .gtm-strategic-questions { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:.65rem; margin:1.8rem 0 2rem; max-width:760px; }
        .gtm-question-chip { border-top:1px solid rgba(11,31,51,.12); padding:.85rem .2rem 0; }
        .gtm-question-en { color:var(--gtm-soft-blue); font-size:.67rem; font-weight:780; letter-spacing:.1em; }
        .gtm-question-cn { color:var(--gtm-navy); font-size:.83rem; font-weight:680; margin-top:.3rem; }
        .gtm-flow-visual {
            background:rgba(255,255,255,.65); -webkit-backdrop-filter:blur(24px); backdrop-filter:blur(24px);
            border:1px solid rgba(255,255,255,.6); border-radius:24px; padding:1.6rem;
            box-shadow:0 20px 60px rgba(15,30,60,.08), inset 0 1px 0 rgba(255,255,255,.85);
        }
        .gtm-flow-label { color:var(--gtm-muted); font-size:.65rem; font-weight:780; letter-spacing:.12em; margin-bottom:1rem; }
        .gtm-flow-node { position:relative; color:var(--gtm-navy); font-size:.83rem; font-weight:680; background:rgba(247,250,253,.8); border:1px solid rgba(11,31,51,.07); border-radius:12px; padding:.75rem .85rem .75rem 2rem; }
        .gtm-flow-node::before { content:""; position:absolute; left:.8rem; top:50%; width:6px; height:6px; border-radius:50%; background:var(--gtm-cyan); box-shadow:0 0 0 4px rgba(24,199,211,.1); }
        .gtm-flow-connector { width:1px; height:22px; margin:0 0 0 1rem; background:linear-gradient(var(--gtm-cyan),rgba(91,141,239,.25)); position:relative; overflow:hidden; }
        .gtm-flow-connector::after { content:""; position:absolute; inset:-100% 0 auto; height:50%; background:#FFFFFF; animation:gtm-flow-pulse 2.8s ease-in-out infinite; }
        @keyframes gtm-flow-pulse { 0%{transform:translateY(-100%)} 65%,100%{transform:translateY(400%)} }
        .gtm-product-metadata { display:flex; align-items:flex-end; justify-content:space-between; gap:1.5rem; margin-top:3rem; padding-top:1rem; border-top:1px solid rgba(11,31,51,.07); color:#526579; font-size:12px; line-height:1.55; letter-spacing:.02em; opacity:.45; }
        .gtm-product-metadata-name { font-weight:680; }
        .gtm-product-metadata-scope { text-align:center; }
        .gtm-product-metadata-year { font-variant-numeric:tabular-nums; }
        .st-key-opening_screen .stButton > button {
            background: var(--gtm-navy); color: #FFFFFF; border-color: var(--gtm-navy);
            box-shadow: 0 8px 24px rgba(11,31,51,.16);
        }
        .st-key-opening_screen .stButton > button:hover { background: #18344F; color:#FFFFFF; }

        .gtm-journey-shell,
        .gtm-recommendation,
        .gtm-product-summary,
        [class*="st-key-capability_choice"],
        .gtm-channel-result,
        .gtm-proposal-cover,
        .gtm-context {
            background: rgba(255,255,255,.65);
            -webkit-backdrop-filter: blur(24px) saturate(135%);
            backdrop-filter: blur(24px) saturate(135%);
            border: 1px solid rgba(255,255,255,.6);
            box-shadow: 0 20px 60px rgba(15,30,60,.08), inset 0 1px 0 rgba(255,255,255,.82);
        }
        .gtm-recommendation,
        .gtm-product-summary,
        [class*="st-key-capability_choice"],
        .gtm-channel-result,
        .gtm-proposal-cover { border-radius: 22px; }
        .gtm-recommendation,
        .gtm-product-summary,
        [class*="st-key-capability_choice"],
        .gtm-channel-result,
        .gtm-proposal-cover,
        .st-key-opening_screen { position: relative; isolation: isolate; }
        .gtm-recommendation::before,
        .gtm-product-summary::before,
        [class*="st-key-capability_choice"]::before,
        .gtm-channel-result::before,
        .gtm-proposal-cover::before,
        .st-key-opening_screen::before {
            content: "";
            position: absolute;
            inset: 0;
            z-index: 0;
            border-radius: inherit;
            opacity: .035;
            pointer-events: none;
            mix-blend-mode: soft-light;
            background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 180 180' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.82' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='.85'/%3E%3C/svg%3E");
        }
        @supports not ((-webkit-backdrop-filter: blur(1px)) or (backdrop-filter: blur(1px))) {
            .gtm-journey-shell, .gtm-recommendation, .gtm-product-summary,
            [class*="st-key-capability_choice"], .gtm-channel-result,
            .gtm-proposal-cover, .gtm-context { background: rgba(255,255,255,.96); }
        }

        .gtm-card, .gtm-dimension-card, .gtm-evidence-guide, .gtm-boundary,
        [data-testid="stDataFrame"], [data-testid="stExpander"] {
            background: #FFFFFF;
            border-color: var(--gtm-line);
            box-shadow: 0 5px 20px rgba(15,30,50,.045);
        }
        .gtm-card.gtm-recommendation {
            background: rgba(255,255,255,.65);
            border: 1px solid rgba(255,255,255,.6);
            border-top: 3px solid var(--gtm-cyan);
            box-shadow: 0 20px 60px rgba(15,30,60,.08), inset 0 1px 0 rgba(255,255,255,.82);
        }
        .gtm-market-score strong, .gtm-product-summary-score { color: #0E9EAA; }
        .gtm-check { color: var(--gtm-positive); }
        .gtm-strategy-item { background: rgba(247,249,252,.86); border: 1px solid #EEF2F6; }
        .gtm-dimension-card.confidence-high .gtm-dimension-score { color: var(--gtm-positive); }
        .gtm-dimension-card.confidence-medium .gtm-dimension-score { color: #315B7D; }
        .gtm-dimension-card.confidence-low .gtm-dimension-score { color: var(--gtm-muted); }

        .gtm-product-visual {
            background: linear-gradient(145deg, #EAF1F5, #F8FBFC);
            border-right: 1px solid var(--gtm-line);
        }
        .gtm-product-visual::after { border-color: rgba(11,31,51,.16); }
        .gtm-product-visual .gtm-label { color: var(--gtm-accent); }
        .gtm-product-visual .gtm-product-summary-name { color: var(--gtm-navy); }
        .gtm-product-visual .gtm-note { color: var(--gtm-muted); }
        .gtm-product-summary-item { background: transparent; }

        .gtm-channel-result, .gtm-proposal-cover { color: var(--gtm-ink); }
        .gtm-channel-result .gtm-label, .gtm-proposal-cover .gtm-eyebrow { color: var(--gtm-accent); }
        .gtm-channel-mode, .gtm-proposal-title, .gtm-proposal-cover .gtm-value { color: var(--gtm-navy); }
        .gtm-channel-meta, .gtm-proposal-cover .gtm-note { color: var(--gtm-muted); }
        .gtm-channel-alt { border-left-color: var(--gtm-line); }
        .gtm-proposal-cover .gtm-summary-grid { border-top-color: var(--gtm-line); }

        .stButton > button, .stDownloadButton > button, [data-testid="stExpander"] summary {
            transition: transform 210ms ease-out, box-shadow 210ms ease-out, border-color 210ms ease-out, background-color 210ms ease-out;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            transform: translateY(-2px) scale(1.03);
            box-shadow: 0 10px 24px rgba(15,30,50,.12);
        }
        .stButton > button:active, .stDownloadButton > button:active { transform: scale(.985); box-shadow: 0 3px 10px rgba(15,30,50,.08); }
        .stButton > button:focus-visible, .stDownloadButton > button:focus-visible,
        [data-testid="stExpander"] summary:focus-visible {
            outline: 3px solid rgba(0,166,166,.24); outline-offset: 2px;
        }
        .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
            background: var(--gtm-navy); border-color: var(--gtm-navy); box-shadow: 0 6px 18px rgba(11,31,51,.14);
        }
        .stButton > button[kind="secondary"] { background:#FFFFFF; color:var(--gtm-navy); border-color:#D8E0E8; }
        [class*="st-key-capability_choice"] .stButton > button[kind="primary"] {
            position: relative;
            background: rgba(0,166,166,.09);
            border: 1px solid var(--gtm-accent);
            color: #0F5F60;
            box-shadow: inset 0 0 0 1px rgba(0,166,166,.08);
        }
        [class*="st-key-capability_choice"] .stButton > button[kind="primary"]::before {
            content: ""; width: 6px; height: 6px; border-radius: 50%; background: var(--gtm-accent); margin-right: 5px;
        }
        [class*="st-key-capability_choice"]:has(.stButton > button[kind="primary"]) {
            border-color: rgba(24,199,211,.62);
            background: rgba(255,255,255,.86);
            box-shadow: 0 16px 42px rgba(24,150,165,.10), inset 3px 0 0 var(--gtm-cyan);
        }

        [class*="st-key-decision_action"] { margin:1rem 0 2.2rem; }
        [class*="st-key-decision_action"] .stButton > button { min-height:3.15rem; padding:.7rem 1.4rem; font-size:.9rem; box-shadow:0 12px 30px rgba(11,31,51,.16); }
        .st-key-market_control_panel {
            background:rgba(255,255,255,.68); -webkit-backdrop-filter:blur(22px); backdrop-filter:blur(22px);
            border:1px solid rgba(24,199,211,.22); border-left:3px solid var(--gtm-cyan); border-radius:20px;
            padding:1.35rem 1.4rem .75rem; margin:1rem 0 2.2rem; box-shadow:0 14px 42px rgba(15,30,60,.065);
            transition:transform 220ms ease-out,box-shadow 220ms ease-out,border-color 220ms ease-out;
        }
        .st-key-market_control_panel:hover { transform:translateY(-3px); border-color:rgba(24,199,211,.36); box-shadow:0 20px 52px rgba(15,30,60,.085); }
        .gtm-control-title { color:var(--gtm-navy); font-size:1rem; font-weight:740; }
        .gtm-control-copy { color:var(--gtm-muted); font-size:.76rem; margin:.28rem 0 1rem; }
        .st-key-market_control_panel [data-testid="stForm"] { background:transparent; }
        .st-key-market_control_panel [data-testid="stFormSubmitButton"] button { min-width:150px; }
        [class*="st-key-supporting_evidence"] { margin-top:.5rem; }
        [class*="st-key-supporting_evidence"] [data-testid="stExpander"], .st-key-market_appendix [data-testid="stExpander"] {
            background:rgba(255,255,255,.5); border-color:#E8EDF3; box-shadow:none; opacity:.88;
        }
        [class*="st-key-supporting_evidence"] [data-testid="stExpander"] summary, .st-key-market_appendix [data-testid="stExpander"] summary { color:var(--gtm-muted); font-size:.8rem; }

        .gtm-recommendation, .gtm-product-summary, [class*="st-key-capability_choice"], .gtm-channel-result, .gtm-proposal-cover {
            transition: transform 240ms ease-out, box-shadow 240ms ease-out, border-color 240ms ease-out;
        }
        .gtm-recommendation:hover, .gtm-product-summary:hover, [class*="st-key-capability_choice"]:hover, .gtm-channel-result:hover, .gtm-proposal-cover:hover {
            transform: translateY(-6px);
            box-shadow:0 26px 70px rgba(15,30,60,.105), inset 0 1px 0 rgba(255,255,255,.88);
        }

        .gtm-score-track { height:4px; background:#E9EFF5; border-radius:999px; overflow:hidden; margin:.45rem 0 .65rem; }
        .gtm-score-fill { height:100%; border-radius:inherit; background:linear-gradient(90deg,var(--gtm-soft-blue),var(--gtm-cyan)); }
        .confidence-high .gtm-score-fill { background:linear-gradient(90deg,#15836F,var(--gtm-success)); }
        .confidence-low .gtm-score-fill { background:linear-gradient(90deg,#94A3B8,#CBD5E1); }
        .gtm-product-tags { display:flex; flex-wrap:wrap; gap:.4rem; margin-top:.7rem; }
        .gtm-product-tag { color:#315B7D; background:rgba(91,141,239,.09); border:1px solid rgba(91,141,239,.14); border-radius:999px; padding:.28rem .55rem; font-size:.65rem; font-weight:690; }
        .gtm-evidence-layer-label { color:var(--gtm-cyan); font-size:.64rem; font-weight:760; letter-spacing:.15em; margin:2.1rem 0 .75rem; }
        [class*="st-key-evidence_visualization"] {
            background:rgba(255,255,255,.64); -webkit-backdrop-filter:blur(20px); backdrop-filter:blur(20px);
            border:1px solid rgba(255,255,255,.72); border-radius:20px; padding:1.05rem 1.1rem .45rem;
            box-shadow:0 14px 44px rgba(15,30,60,.07); margin:.4rem 0 1rem;
        }
        .gtm-chart-title { color:var(--gtm-navy); font-size:.98rem; font-weight:760; letter-spacing:-.015em; }
        .gtm-chart-copy { color:var(--gtm-muted); font-size:.72rem; line-height:1.55; margin:.3rem 0 .2rem; min-height:2.2rem; }
        .gtm-channel-logic { display:grid; grid-template-columns:minmax(0,1fr) auto minmax(220px,.62fr); gap:1rem; align-items:stretch; padding:.65rem 0 .8rem; }
        .gtm-channel-inputs { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:.65rem; }
        .gtm-channel-logic-card { background:rgba(255,255,255,.72); border:1px solid rgba(11,31,51,.08); border-radius:14px; padding:.85rem; min-width:0; }
        .gtm-channel-logic-label { color:var(--gtm-muted); font-size:.6rem; font-weight:760; letter-spacing:.1em; text-transform:uppercase; }
        .gtm-channel-logic-value { color:var(--gtm-navy); font-size:.82rem; font-weight:720; line-height:1.45; margin-top:.42rem; overflow-wrap:anywhere; }
        .gtm-channel-logic-arrow { align-self:center; color:var(--gtm-cyan); font-size:1.4rem; font-weight:400; padding:0 .15rem; }
        .gtm-channel-logic-output { background:rgba(24,174,185,.08); border-color:rgba(24,174,185,.24); display:flex; flex-direction:column; justify-content:center; }
        .gtm-channel-logic-output .gtm-channel-logic-value { font-size:1.15rem; }
        [data-testid="stToast"] {
            background: rgba(255,255,255,.82) !important;
            -webkit-backdrop-filter: blur(18px) saturate(140%);
            backdrop-filter: blur(18px) saturate(140%);
            border: 1px solid rgba(15,30,50,.10);
            border-left: 3px solid var(--gtm-positive);
            border-radius: 12px;
            box-shadow: 0 14px 38px rgba(15,30,50,.13);
            color: var(--gtm-ink);
        }

        main .block-container { animation: gtm-screen-enter 420ms cubic-bezier(.22,1,.36,1) both; }

        html.gtm-motion-ready .gtm-reveal:not(.gtm-reveal-visible) {
            opacity: 0;
            transform: translateY(40px) scale(.985);
        }
        .gtm-reveal {
            transition: opacity 600ms cubic-bezier(.22,1,.36,1), transform 600ms cubic-bezier(.22,1,.36,1);
            transition-delay: var(--gtm-reveal-delay, 0ms);
        }
        .gtm-reveal.gtm-reveal-visible { opacity: 1; transform: translateY(0) scale(1); }
        .gtm-toast-note { color: var(--gtm-positive); }

        @media (max-width: 900px) {
            .stApp::before { opacity: .55; transform: none; }
            .gtm-journey-shell { -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px); }
            .gtm-opening-layout { grid-template-columns:1fr; }
            .gtm-flow-visual { max-width:620px; }
            .gtm-channel-logic { grid-template-columns:1fr; }
            .gtm-channel-logic-arrow { transform:rotate(90deg); justify-self:center; }
        }
        @media (max-width: 600px) {
            .gtm-strategic-questions { grid-template-columns:1fr; }
            .gtm-product-metadata { align-items:flex-start; flex-direction:column; gap:.25rem; }
            .gtm-product-metadata-scope { text-align:left; }
            .gtm-channel-inputs { grid-template-columns:1fr; }
        }
        @media (prefers-reduced-motion: reduce) {
            html { scroll-behavior: auto !important; }
            *, *::before, *::after { animation-duration: .001ms !important; animation-iteration-count: 1 !important; transition-duration: .001ms !important; }
            .stApp::before, .st-key-opening_screen::after { transform: none !important; }
            html.gtm-motion-ready .gtm-reveal:not(.gtm-reveal-visible), .gtm-reveal { opacity: 1 !important; transform: none !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def inject_motion_effects() -> None:
    """Progressive enhancement for decorative parallax and one-time scroll reveals."""
    components.html(
        """
        <script>
        (() => {
          try {
            const host = window.parent;
            const doc = host.document;
            if (!doc || !doc.documentElement) return;
            if (host.__evGtmMotionCleanup) host.__evGtmMotionCleanup();

            const reduceMotion = host.matchMedia('(prefers-reduced-motion: reduce)').matches;
            const revealSelector = [
              '.gtm-section-kicker', '.gtm-workspace-step', '.gtm-context',
              '.gtm-recommendation', '.gtm-product-summary', '.gtm-dimension-grid',
              '[class*="st-key-capability_choice"]', '.gtm-channel-result',
              '.gtm-evidence-guide', '.gtm-boundary', '.gtm-proposal-cover',
              '.gtm-card', '[data-testid="stExpander"]'
            ].join(',');
            let observer = null;
            let frame = 0;
            const scrollHost = doc.querySelector('[data-testid="stMain"]') || host;

            const bindReveal = () => {
              const nodes = Array.from(doc.querySelectorAll(revealSelector));
              nodes.forEach((node, index) => {
                if (node.dataset.gtmRevealBound) return;
                node.dataset.gtmRevealBound = '1';
                node.classList.add('gtm-reveal');
                node.style.setProperty('--gtm-reveal-delay', `${(index % 5) * 75}ms`);
                if (reduceMotion || !observer) node.classList.add('gtm-reveal-visible');
                else observer.observe(node);
              });
            };

            if (!reduceMotion && 'IntersectionObserver' in host) {
              observer = new host.IntersectionObserver((entries) => {
                entries.forEach((entry) => {
                  if (!entry.isIntersecting) return;
                  entry.target.classList.add('gtm-reveal-visible');
                  observer.unobserve(entry.target);
                });
              }, {
                root: scrollHost === host ? null : scrollHost,
                rootMargin: '0px 0px -8% 0px',
                threshold: 0.08
              });
            }

            const updateParallax = () => {
              frame = 0;
              if (reduceMotion || host.innerWidth < 900) return;
              const scrollTop = scrollHost === host ? host.scrollY : scrollHost.scrollTop;
              const y = Math.min(scrollTop * 0.5, 360);
              doc.documentElement.style.setProperty('--gtm-parallax-y', `${y}px`);
            };
            const onScroll = () => {
              if (!frame) frame = host.requestAnimationFrame(updateParallax);
            };

            doc.documentElement.classList.add('gtm-motion-ready');
            bindReveal();
            scrollHost.addEventListener('scroll', onScroll, { passive: true });
            updateParallax();

            const rebindTimer = host.setTimeout(bindReveal, 180);

            host.__evGtmMotionCleanup = () => {
              scrollHost.removeEventListener('scroll', onScroll);
              if (frame) host.cancelAnimationFrame(frame);
              if (observer) observer.disconnect();
              host.clearTimeout(rebindTimer);
            };
          } catch (_) {
            /* Progressive enhancement: static UI remains fully usable. */
          }
        })();
        </script>
        """,
        height=0,
        width=0,
    )


def render_product_hero() -> None:
    with st.container(key="legacy_test_title"):
        st.title("EV GTM Strategy Platform")
    st.markdown(
        """
        <div class="gtm-opening-layout">
          <div class="gtm-opening-left">
            <div class="gtm-opening-kicker">EV GTM STRATEGY PLATFORM</div>
            <div class="gtm-opening-title">新能源汽车<br>市场进入决策平台</div>
            <div class="gtm-opening-copy">将市场机会识别、产品匹配、渠道设计与管理层方案生成，整合为一套完整且可解释的 GTM 决策流程。</div>
            <div class="gtm-strategic-questions">
              <div class="gtm-question-chip"><div class="gtm-question-en">WHERE TO PLAY</div><div class="gtm-question-cn">进入哪个市场？</div></div>
              <div class="gtm-question-chip"><div class="gtm-question-en">WHAT TO SELL</div><div class="gtm-question-cn">选择什么车型？</div></div>
              <div class="gtm-question-chip"><div class="gtm-question-en">HOW TO WIN</div><div class="gtm-question-cn">如何进入市场？</div></div>
            </div>
          </div>
          <div class="gtm-flow-visual">
            <div class="gtm-flow-label">DECISION FLOW</div>
            <div class="gtm-flow-node">Market Intelligence</div><div class="gtm-flow-connector"></div>
            <div class="gtm-flow-node">Product Fit</div><div class="gtm-flow-connector"></div>
            <div class="gtm-flow-node">Channel Strategy</div><div class="gtm-flow-connector"></div>
            <div class="gtm-flow-node">Executive Proposal</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_product_metadata() -> None:
    st.markdown(
        """
        <div class="gtm-product-metadata">
          <div class="gtm-product-metadata-name">Designed &amp; Built by Liu Qi</div>
          <div class="gtm-product-metadata-scope">GTM Strategy · Product Analytics · Business Operations</div>
          <div class="gtm-product-metadata-year">2026</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def scroll_stage_to_top() -> None:
    """Scroll the Streamlit main viewport after a stage transition without touching app state."""
    components.html(
        """
        <script>
        (() => {
          try {
            const host = window.parent;
            const doc = host.document;
            const main = doc.querySelector('[data-testid="stMain"]');
            const behavior = host.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';
            host.requestAnimationFrame(() => {
              if (main && typeof main.scrollTo === 'function') main.scrollTo({ top: 0, behavior });
              if (typeof host.scrollTo === 'function') host.scrollTo({ top: 0, behavior });
              host.setTimeout(() => {
                if (main && typeof main.scrollTo === 'function') main.scrollTo({ top: 0, behavior: 'auto' });
                if (typeof host.scrollTo === 'function') host.scrollTo({ top: 0, behavior: 'auto' });
              }, behavior === 'smooth' ? 520 : 0);
            });
          } catch (_) {
            /* Scrolling is progressive enhancement only. */
          }
        })();
        </script>
        """,
        height=0,
        width=0,
    )


def render_floating_navigation(current_stage: str):
    stages = [
        ("Where to Play", "01", "Market Selection", "寻找优先进入市场"),
        ("What to Sell", "02", "Product Fit", "确定目标车型"),
        ("How to Win", "03", "Channel Strategy", "设计进入路径"),
        ("GTM Proposal", "04", "GTM Proposal", "生成管理层建议"),
    ]
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] { display:block !important; background:transparent; border:0; }
        [data-testid="stSidebarContent"] { background:transparent; padding:1rem .75rem; }
        .st-key-command_navigation { background:rgba(248,250,252,.78); -webkit-backdrop-filter:blur(22px); backdrop-filter:blur(22px); border:1px solid rgba(255,255,255,.72); border-radius:22px; padding:1rem .72rem; box-shadow:0 18px 50px rgba(15,30,60,.08); }
        .gtm-nav-brand { color:#0B1F33; font-size:.68rem; font-weight:800; letter-spacing:.12em; padding:.35rem .45rem .9rem; }
        [class*="st-key-command_nav_"] { border-radius:13px; padding:.4rem .5rem .5rem; margin:.25rem 0; border-left:3px solid transparent; transition:background 180ms ease,border-color 180ms ease,transform 180ms ease; }
        [class*="st-key-command_nav_"]:hover { background:rgba(255,255,255,.8); transform:translateX(2px); }
        [class*="st-key-command_nav_active"] { background:#FFFFFF; border-left-color:#18C7D3; box-shadow:0 7px 20px rgba(15,30,60,.065); }
        [class*="st-key-command_nav_"] .stButton > button { background:transparent !important; color:#64748B !important; border:0 !important; box-shadow:none !important; justify-content:flex-start; padding:.25rem .15rem; min-height:2rem; font-size:.79rem; }
        [class*="st-key-command_nav_active"] .stButton > button { color:#0B1F33 !important; }
        [class*="st-key-command_nav_"] [data-testid="stCaptionContainer"] p { color:#94A3B8; font-size:.66rem; padding-left:.15rem; margin-top:-.25rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    selected = None
    with st.sidebar:
        with st.container(key="command_navigation"):
            st.markdown('<div class="gtm-nav-brand">EV GTM COMMAND CENTER</div>', unsafe_allow_html=True)
            for stage, number, title, copy in stages:
                state = "active" if stage == current_stage else "idle"
                with st.container(key=f"command_nav_{state}_{number}"):
                    if st.button(f"{number}  {title}", key=f"command_nav_button_{number}", width="stretch"):
                        selected = stage
                    st.caption(copy)
    return selected


def render_journey_progress(current_stage: str) -> None:
    stages = [
        ("Where to Play", "01", "Market", "市场选择"),
        ("What to Sell", "02", "Product", "产品匹配"),
        ("How to Win", "03", "Channel", "渠道策略"),
        ("GTM Proposal", "04", "Proposal", "管理层方案"),
    ]
    current_index = [item[0] for item in stages].index(current_stage)
    items = []
    for index, (_, number, title, copy) in enumerate(stages):
        state = "is-active" if index == current_index else "is-complete" if index < current_index else ""
        items.append(
            f'<div class="gtm-progress-step {state}"><strong>{number} {escape(title)}</strong>{escape(copy)}</div>'
        )
    st.markdown(
        f'<div class="gtm-journey-shell"><div class="gtm-journey-topline">'
        f'<div class="gtm-journey-brand">GTM JOURNEY</div><div class="gtm-journey-status">STEP {current_index + 1} / 4</div>'
        f'</div><div class="gtm-progress-track">{"".join(items)}</div></div>',
        unsafe_allow_html=True,
    )


def render_strategy_questions() -> None:
    st.markdown(
        """
        <div class="gtm-feature-section">
          <div class="gtm-feature-heading">从战略问题出发</div>
          <div class="gtm-feature-intro">平台围绕新能源汽车企业进入新市场时的三项核心判断组织分析，而非从数据表或图表开始。</div>
          <div class="gtm-feature-grid">
            <div class="gtm-feature-card">
              <div class="gtm-feature-number">01</div>
              <div class="gtm-feature-title">市场选择</div>
              <div class="gtm-feature-en">Where to Play</div>
              <div class="gtm-feature-copy">识别优先进入城市，建立可解释的市场机会排序。</div>
            </div>
            <div class="gtm-feature-card">
              <div class="gtm-feature-number">02</div>
              <div class="gtm-feature-title">产品匹配</div>
              <div class="gtm-feature-en">What to Sell</div>
              <div class="gtm-feature-copy">判断车型与目标市场需求、购买力和使用环境的匹配程度。</div>
            </div>
            <div class="gtm-feature-card">
              <div class="gtm-feature-number">03</div>
              <div class="gtm-feature-title">渠道策略</div>
              <div class="gtm-feature-en">How to Win</div>
              <div class="gtm-feature-copy">结合市场条件与企业执行能力，设计可落地的渠道进入路径。</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_command_center_flow():
    st.markdown(
        '<div class="gtm-command-flow"><div class="gtm-command-flow-heading">Decision Flow</div>'
        '<div class="gtm-command-flow-copy">从城市机会识别到管理层建议，按顺序推进市场进入决策。</div></div>',
        unsafe_allow_html=True,
    )
    stages = [
        ("01", "Market Selection", "城市机会识别", "Where to Play"),
        ("02", "Product Fit", "车型需求匹配", "What to Sell"),
        ("03", "Channel Strategy", "进入路径设计", "How to Win"),
        ("04", "Executive Proposal", "管理层决策建议", "GTM Proposal"),
    ]
    selected_stage = None
    columns = st.columns(4)
    for column, (number, title, copy, stage) in zip(columns, stages):
        with column:
            with st.container(key=f"flow_card_{number}"):
                if st.button(
                    f"{number}  {title}\n\n{copy}",
                    key=f"flow_button_{number}",
                    width="stretch",
                ):
                    selected_stage = stage
    return selected_stage


def render_decision_framework() -> None:
    st.markdown(
        """
        <div class="gtm-framework">
          <div class="gtm-framework-title">Decision Framework</div>
          <div class="gtm-framework-copy">该平台将企业市场进入判断流程结构化，帮助战略团队快速形成进入建议。</div>
          <div class="gtm-framework-flow">
            <span class="gtm-framework-step">Market Intelligence</span><span class="gtm-framework-arrow">→</span>
            <span class="gtm-framework-step">Market Ranking</span><span class="gtm-framework-arrow">→</span>
            <span class="gtm-framework-step">Product Fit</span><span class="gtm-framework-arrow">→</span>
            <span class="gtm-framework-step">Channel Strategy</span><span class="gtm-framework-arrow">→</span>
            <span class="gtm-framework-step">Executive Proposal</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
def render_compact_header() -> None:
    st.markdown(
        '<div class="gtm-compact-header"><strong>新能源汽车市场进入决策平台</strong><span>GTM Decision Workspace</span></div>',
        unsafe_allow_html=True,
    )


def _data_year_label(bundle) -> str:
    years = sorted(
        {
            int(year)
            for frame in (bundle.markets, bundle.products, bundle.channels)
            for year in frame["data_year"].dropna().unique()
        }
    )
    if not years:
        return "未标注"
    return str(years[0]) if len(years) == 1 else f"{years[0]}–{years[-1]}"


def _field_completeness(bundle) -> float:
    present = sum(int(frame.notna().sum().sum()) for frame in (bundle.markets, bundle.products, bundle.channels))
    total = sum(int(frame.shape[0] * frame.shape[1]) for frame in (bundle.markets, bundle.products, bundle.channels))
    return present / total if total else 0.0


def render_data_foundation(report, bundle) -> None:
    data_year = _data_year_label(bundle)
    st.markdown(
        f"""
        <div class="gtm-card">
          <div class="gtm-eyebrow">STRATEGY INTELLIGENCE</div>
          <div class="gtm-card-title">战略输入基础</div>
          <div class="gtm-insight-grid">
            <div class="gtm-insight-card"><div class="gtm-insight-value">{report.row_counts['markets']}</div><div class="gtm-insight-title">Market Intelligence</div><div class="gtm-insight-copy">城市市场样本，用于识别市场机会与进入优先级。</div></div>
            <div class="gtm-insight-card"><div class="gtm-insight-value">{report.row_counts['products']}</div><div class="gtm-insight-title">EV Product Benchmark</div><div class="gtm-insight-copy">新能源汽车车型，用于建立产品市场匹配参照。</div></div>
            <div class="gtm-insight-card"><div class="gtm-insight-value">{report.row_counts['channels']}</div><div class="gtm-insight-title">Channel Cases</div><div class="gtm-insight-copy">典型渠道案例，用于讨论直营、合作与混合进入路径。</div></div>
          </div>
          <div class="gtm-note"><strong>Data Year：</strong>{data_year}　·　<strong>数据用途：</strong>市场优先级筛选、产品匹配与渠道策略讨论。</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_data_coverage(bundle) -> None:
    st.markdown(
        f"""
        <div class="gtm-card">
          <div class="gtm-card-title">数据覆盖范围</div>
          <div class="gtm-coverage-grid">
            <div class="gtm-coverage-item">
              <div class="gtm-coverage-title">城市覆盖｜{len(bundle.markets)} 个样本</div>
              <div class="gtm-coverage-copy">覆盖一线、新一线、二线及成长型城市样本。</div>
              <div class="gtm-coverage-context">当前城市库用于验证市场进入决策逻辑和城市优先级比较，不代表完整中国城市数据库。</div>
            </div>
            <div class="gtm-coverage-item">
              <div class="gtm-coverage-title">车型覆盖｜{len(bundle.products)} 款样本</div>
              <div class="gtm-coverage-copy">覆盖多个新能源车型价格区间、车身形式和产品定位，用于产品市场匹配分析。</div>
              <div class="gtm-coverage-context">车型样本用于建立行业 Benchmark，并支持自定义新产品的相对定位评估。</div>
            </div>
            <div class="gtm-coverage-item">
              <div class="gtm-coverage-title">渠道案例｜{len(bundle.channels)} 个样本</div>
              <div class="gtm-coverage-copy">覆盖直营模式、经销商模式、代理模式和混合模式等主要新能源汽车渠道路径。</div>
              <div class="gtm-coverage-context">渠道案例用于提取典型市场进入模式，不代表完整全国销售网络。</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_proposal_data_freshness(bundle) -> None:
    data_year = _data_year_label(bundle)
    st.markdown(
        f"""
        <div class="gtm-card">
          <div class="gtm-eyebrow">数据时效性说明</div>
          <div class="gtm-card-title">方案数据基础</div>
          <div class="gtm-evidence-grid">
            <div class="gtm-evidence-item"><div class="gtm-label">数据年份（Data Year）</div><div class="gtm-value">{data_year} 年</div></div>
            <div class="gtm-evidence-item"><div class="gtm-label">市场数据</div><div class="gtm-value">公开统计与行业研究</div></div>
            <div class="gtm-evidence-item"><div class="gtm-label">产品数据</div><div class="gtm-value">官方参数与公开资料</div></div>
            <div class="gtm-evidence-item"><div class="gtm-label">渠道数据</div><div class="gtm-value">企业披露与公开案例</div></div>
          </div>
          <div class="gtm-note"><strong>数据适用范围：</strong>数据主要用于战略方向判断和市场优先级筛选。<strong>数据年份：</strong>{data_year}。正式市场进入决策仍需结合企业内部销售数据、渠道资源和最新市场信息进行业务复核。</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def proposal_data_freshness_appendix(bundle) -> str:
    data_year = _data_year_label(bundle)
    return f"""

## 数据年份与使用限制

- 数据年份（Data Year）：**{data_year} 年**
- 数据来源：公开统计与行业研究、车企官网及车型公开参数、企业披露与公开渠道案例。
- 数据适用范围：数据主要用于战略方向判断和市场优先级筛选。
- 数据限制（Data Limitation）：部分指标包含专家估算、人工标注和标准化归类；当前样本用于支持典型决策逻辑验证。
- 业务复核要求：正式市场进入决策仍需结合企业内部销售数据、渠道资源和最新市场信息进行业务复核。
"""


def render_section_header(legacy_key: str, legacy_title: str, kicker: str, title: str, copy: str) -> None:
    with st.container(key=f"legacy_header_{legacy_key}"):
        st.header(legacy_title)
    st.markdown(
        f'<div class="gtm-section-kicker">{escape(kicker)}</div><div class="gtm-section-title">{escape(title)}</div><div class="gtm-section-copy">{escape(copy)}</div>',
        unsafe_allow_html=True,
    )


def render_workspace_step(index: str, title: str, copy: str) -> None:
    st.markdown(
        f'<div class="gtm-workspace-step"><div class="gtm-workspace-index">{escape(index)}</div>'
        f'<div class="gtm-workspace-title">{escape(title)}</div>'
        f'<div class="gtm-workspace-copy">{escape(copy)}</div></div>',
        unsafe_allow_html=True,
    )


def render_channel_strategy_formula() -> None:
    st.markdown(
        """
        <div class="gtm-card-title">渠道策略形成逻辑</div>
        <div class="gtm-formula">
          <div class="gtm-formula-item">市场环境</div><div class="gtm-formula-symbol">+</div>
          <div class="gtm-formula-item">产品定位</div><div class="gtm-formula-symbol">+</div>
          <div class="gtm-formula-item">企业执行能力</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_channel_logic_visual(market_result, product_profile, capability, channel_result) -> None:
    """Render an evidence-only relationship view without deriving a new recommendation."""
    market_value = f"{market_result.city_name} · {TIER_LABELS.get(market_result.city_tier, market_result.city_tier)}"
    positioning = POSITIONING_LABELS.get(str(product_profile["positioning"]), str(product_profile["positioning"]))
    product_value = f"{product_profile['powertrain']} · {positioning}"
    company_value = (
        f"渠道 {LEVEL_LABELS.get(capability.channel_capability, capability.channel_capability)} · "
        f"资本 {LEVEL_LABELS.get(capability.capital_level, capability.capital_level)} · "
        f"直营 {LEVEL_LABELS.get(capability.direct_operation_capability, capability.direct_operation_capability)}"
    )
    recommendation = CHANNEL_LABELS.get(channel_result.recommended_channel, channel_result.recommended_channel)
    with st.container(key="evidence_visualization_channel_logic"):
        st.markdown(
            f"""
            <div class="gtm-chart-title">企业能力 → 渠道策略形成逻辑</div>
            <div class="gtm-chart-copy">该关系图汇总本次推荐已使用的市场、产品与企业能力输入，说明渠道策略并非固定答案。</div>
            <div class="gtm-channel-logic">
              <div class="gtm-channel-inputs">
                <div class="gtm-channel-logic-card"><div class="gtm-channel-logic-label">市场环境</div><div class="gtm-channel-logic-value">{escape(market_value)}</div></div>
                <div class="gtm-channel-logic-card"><div class="gtm-channel-logic-label">产品定位</div><div class="gtm-channel-logic-value">{escape(product_value)}</div></div>
                <div class="gtm-channel-logic-card"><div class="gtm-channel-logic-label">企业能力</div><div class="gtm-channel-logic-value">{escape(company_value)}</div></div>
              </div>
              <div class="gtm-channel-logic-arrow" aria-hidden="true">→</div>
              <div class="gtm-channel-logic-card gtm-channel-logic-output"><div class="gtm-channel-logic-label">推荐渠道模式</div><div class="gtm-channel-logic-value">{escape(recommendation)}</div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_product_decision_summary(result, product_profile) -> None:
    reasons = "<br>".join(escape(localize_text(reason)) for reason in result.sales_reasons)
    persona = escape(str(product_profile["target_persona"]))
    confidence = CONFIDENCE_LABELS.get(result.confidence, result.confidence)
    positioning = POSITIONING_LABELS.get(str(product_profile["positioning"]), str(product_profile["positioning"]))
    price = f"{float(product_profile['price_min']):.1f}–{float(product_profile['price_max']):.1f} 万元"
    segment = escape(str(product_profile["vehicle_segment"]))
    powertrain = escape(str(product_profile["powertrain"]))
    charging = CHARGING_TYPE_LABELS.get(str(product_profile["charging_type"]), str(product_profile["charging_type"]))
    usage = f"{powertrain} · {escape(charging)} · {float(product_profile['range_km']):.0f} km"
    selling_point = escape(str(product_profile["core_selling_points"]))
    tags = "".join(
        f'<span class="gtm-product-tag">{tag}</span>'
        for tag in (segment, escape(positioning), powertrain)
    )
    st.markdown(
        f"""
        <div class="gtm-product-summary">
          <div class="gtm-product-visual"><div><div class="gtm-label">PRODUCT POSITIONING</div><div class="gtm-product-summary-name">{escape(result.product_name)}</div><div class="gtm-note">{escape(result.brand)} · {segment}</div><div class="gtm-product-tags">{tags}</div></div><div class="gtm-note">Future Mobility Product Profile</div></div>
          <div class="gtm-product-summary-item"><div class="gtm-label">目标客群与使用场景</div><div class="gtm-product-summary-copy"><strong>{escape(price)}</strong><br><br><strong>Target Customer</strong><br>{persona}<br><br><strong>Usage Scenario</strong><br>{usage}<br><br><strong>Key Selling Point</strong><br>{selling_point}</div></div>
          <div class="gtm-product-summary-item"><div class="gtm-label">FIT SCORE</div><div class="gtm-product-summary-score">{result.fit_score:.1f}</div><div class="gtm-note">证据覆盖度 {result.evidence_coverage:.0%}<br>支持等级 {escape(confidence)}</div><div class="gtm-note">{reasons}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_channel_recommendation(result) -> None:
    recommended = CHANNEL_LABELS.get(result.recommended_channel, result.recommended_channel)
    alternative = CHANNEL_LABELS.get(result.alternative_channel, result.alternative_channel)
    st.markdown(
        f"""
        <div class="gtm-channel-result">
          <div class="gtm-summary-grid">
            <div><div class="gtm-label">RECOMMENDED CHANNEL</div><div class="gtm-channel-mode">{escape(recommended)}</div><div class="gtm-channel-meta">综合评分 {result.recommended_score:.1f}</div></div>
            <div class="gtm-channel-alt"><div class="gtm-label">ALTERNATIVE PATH</div><div class="gtm-channel-mode">{escape(alternative)}</div><div class="gtm-channel-meta">综合评分 {result.alternative_score:.1f}</div></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_methodology() -> None:
    items = [
        ("市场规模", "25%"),
        ("增长潜力", "25%"),
        ("消费能力", "15%"),
        ("基础设施", "15%"),
        ("竞争优势", "20%"),
    ]
    blocks = "".join(
        f'<div class="gtm-methodology-item"><div class="gtm-methodology-name">{name}</div><div class="gtm-methodology-weight">{weight}</div></div>'
        for name, weight in items
    )
    st.markdown(
        f'<div class="gtm-card"><div class="gtm-card-title">市场机会评分模型</div><div class="gtm-methodology">{blocks}</div><div class="gtm-note">该评分用于评估候选城市的市场进入吸引力，并保留各维度的原始证据与贡献分值。</div></div>',
        unsafe_allow_html=True,
    )


def render_market_recommendation(result, market_row) -> None:
    penetration_stage = result.dimensions["growth_potential"].evidence[1].split("阶段=")[-1]
    stage_label = {"emerging": "导入期", "accelerating": "加速期", "maturing": "成熟发展期", "mature": "成熟期"}.get(
        penetration_stage, penetration_stage
    )
    st.markdown(
        f"""
        <div class="gtm-card gtm-recommendation">
          <div class="gtm-eyebrow">EXECUTIVE RECOMMENDATION · 推荐进入市场</div>
          <div class="gtm-market-name">{escape(result.city_name)}</div>
          <div class="gtm-market-score">市场机会评分 <strong>{result.market_score:.1f}</strong> · 综合排名第 {result.rank} 位</div>
          <div class="gtm-card-title">04 为什么推荐</div>
          <div class="gtm-strategy-grid">
            <div class="gtm-strategy-item">
              <div class="gtm-strategy-title">Market Attractiveness<span>市场吸引力</span></div>
              <div class="gtm-strategy-line"><span class="gtm-check">✓</span>汽车年销量 {float(market_row['auto_sales_volume']):.1f} 万辆</div>
              <div class="gtm-strategy-line"><span class="gtm-check">✓</span>新能源渗透率 {float(market_row['NEV_penetration_rate']):.1f}%</div>
            </div>
            <div class="gtm-strategy-item">
              <div class="gtm-strategy-title">Entry Feasibility<span>进入可行性</span></div>
              <div class="gtm-strategy-line"><span class="gtm-check">✓</span>充电基础设施成熟度：{LEVEL_LABELS.get(str(market_row['charging_infrastructure_level']), market_row['charging_infrastructure_level'])}</div>
              <div class="gtm-strategy-line"><span class="gtm-check">✓</span>政策环境友好度：{LEVEL_LABELS.get(str(market_row['policy_environment']), market_row['policy_environment'])}</div>
            </div>
            <div class="gtm-strategy-item">
              <div class="gtm-strategy-title">Growth Opportunity<span>增长机会</span></div>
              <div class="gtm-strategy-line"><span class="gtm-check">✓</span>新能源市场增速 {float(market_row['NEV_growth_rate']):.1f}%</div>
              <div class="gtm-strategy-line"><span class="gtm-check">✓</span>市场发展阶段：{escape(stage_label)}</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_context(text: str) -> None:
    st.markdown(f'<div class="gtm-context">{escape(localize_text(text))}</div>', unsafe_allow_html=True)


def render_dimension_details(result) -> None:
    cards = []
    for dimension in result.dimensions.values():
        label = DIMENSION_LABELS.get(dimension.name, localize_text(dimension.name))
        confidence = CONFIDENCE_LABELS.get(dimension.confidence, dimension.confidence)
        confidence_class = dimension.confidence if dimension.confidence in {"high", "medium", "low"} else "low"
        evidence = "<br>".join(escape(localize_text(item)) for item in dimension.evidence)
        cards.append(
            f'<div class="gtm-dimension-card confidence-{confidence_class}">'
            f'<div class="gtm-dimension-label">{escape(label)}</div>'
            f'<div class="gtm-dimension-score">{dimension.score:.1f}</div>'
            f'<div class="gtm-score-track"><div class="gtm-score-fill" style="width:{max(0.0, min(100.0, float(dimension.score))):.1f}%"></div></div>'
            f'<div class="gtm-dimension-confidence">证据支持程度：{escape(confidence)}</div>'
            f'<div class="gtm-dimension-evidence">{evidence}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="gtm-dimension-grid">{"".join(cards)}</div>', unsafe_allow_html=True)


def render_evidence_coverage_guide() -> None:
    st.markdown(
        """
        <div class="gtm-evidence-guide">
          <div class="gtm-card-title">证据覆盖度说明</div>
          <div class="gtm-evidence-definition">证据覆盖度用于衡量当前推荐结论被已有数据支持的程度。它不代表预测准确率，而用于展示决策依据的完整程度。</div>
          <div class="gtm-evidence-levels">
            <div class="gtm-evidence-level"><strong>高</strong><br>核心判断有直接数据支持。</div>
            <div class="gtm-evidence-level"><strong>中</strong><br>部分指标依赖代理数据或行业经验。</div>
            <div class="gtm-evidence-level"><strong>低</strong><br>需要进一步结合企业内部数据验证。</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_decision_boundary() -> None:
    st.markdown(
        """
        <div class="gtm-boundary">
          <div class="gtm-boundary-title">决策边界说明</div>
          <div class="gtm-boundary-copy">本方案基于公开市场数据和规则模型生成，用于支持战略讨论和方案评估。正式执行前，需要结合企业内部资源、最新市场信息和商业目标进一步验证。</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_executive_summary(market_result, product_result, channel_result) -> None:
    channel = CHANNEL_LABELS.get(channel_result.recommended_channel, channel_result.recommended_channel)
    st.markdown(
        f"""
        <div class="gtm-proposal-cover">
          <div class="gtm-eyebrow">EXECUTIVE RECOMMENDATION</div>
          <div class="gtm-proposal-title">GTM Recommendation</div>
          <div class="gtm-summary-grid">
            <div class="gtm-summary-item"><div class="gtm-label">目标市场</div><div class="gtm-value">{escape(market_result.city_name)}</div></div>
            <div class="gtm-summary-item"><div class="gtm-label">推荐车型</div><div class="gtm-value">{escape(product_result.product_name)}</div></div>
            <div class="gtm-summary-item"><div class="gtm-label">渠道模式</div><div class="gtm-value">{escape(channel)}</div></div>
            <div class="gtm-summary-item"><div class="gtm-label">证据覆盖度</div><div class="gtm-value">{product_result.evidence_coverage:.0%}</div></div>
          </div>
          <div class="gtm-note">证据覆盖度用于衡量推荐结论被已有数据支持的程度，不代表预测准确率。</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def market_table(results: Iterable) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "排名": result.rank,
                "城市": result.city_name,
                "城市层级": TIER_LABELS.get(result.city_tier, result.city_tier),
                "市场机会评分": result.market_score,
                "市场规模": result.dimensions["market_size"].score,
                "增长潜力": result.dimensions["growth_potential"].score,
                "消费能力": result.dimensions["consumer_affordability"].score,
                "基础设施": result.dimensions["infrastructure_readiness"].score,
                "竞争优势": result.dimensions["competition_advantage"].score,
            }
            for result in results
        ]
    )


def product_table(results: Iterable) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "排名": result.rank,
                "车型": result.product_name,
                "品牌": result.brand,
                "产品市场匹配分": result.fit_score,
                "价格匹配": result.dimensions["price_fit"].score,
                "用户匹配": result.dimensions["user_fit"].score,
                "使用场景匹配": result.dimensions["usage_fit"].score,
                "竞争匹配": result.dimensions["competitive_fit"].score,
                "证据支持等级": CONFIDENCE_LABELS.get(result.confidence, result.confidence),
                "证据覆盖度": result.evidence_coverage,
            }
            for result in results
        ]
    )


def store_role_table(roles: Iterable[dict]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "渠道触点": STORE_TYPE_LABELS.get(role["store_type"], localize_text(role["store_type"])),
                "角色定位": localize_text(role["role"]),
            }
            for role in roles
        ]
    )


def channel_case_table(cases: Iterable[dict]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "案例品牌": case["brand"],
                "渠道模式": CHANNEL_LABELS.get(case["channel_model"], case["channel_model"]),
                "相似度": case["similarity_score"],
                "匹配依据": "、".join(localize_text(reason) for reason in case["match_reasons"]),
                "适用场景": localize_text(case["applicable_scenario"]),
                "补充说明": localize_text(case["notes"]),
            }
            for case in cases
        ]
    )
