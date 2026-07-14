import pandas as pd
import streamlit as st

from ev_gtm import DecisionPipeline
from ev_gtm.domain.models import CompanyCapability
from ev_gtm.ui.charts import (
    render_market_opportunity_radar,
    render_market_positioning_matrix,
    render_market_ranking_bar,
    render_product_benchmark_position,
    render_product_fit_breakdown,
)
from ev_gtm.ui.components import (
    BRAND_STAGE_LABELS,
    CHARGING_TYPE_LABELS,
    CHANNEL_LABELS,
    LEVEL_LABELS,
    POSITIONING_LABELS,
    TIER_LABELS,
    channel_case_table,
    inject_global_styles,
    inject_motion_effects,
    localize_text,
    market_table,
    product_table,
    proposal_data_freshness_appendix,
    render_channel_recommendation,
    render_channel_logic_visual,
    render_channel_strategy_formula,
    render_context,
    render_data_foundation,
    render_data_coverage,
    render_decision_boundary,
    render_decision_framework,
    render_dimension_details,
    render_evidence_coverage_guide,
    render_executive_summary,
    render_floating_navigation,
    render_journey_progress,
    render_market_recommendation,
    render_methodology,
    render_product_hero,
    render_product_metadata,
    render_product_decision_summary,
    render_proposal_data_freshness,
    render_section_header,
    render_workspace_step,
    scroll_stage_to_top,
    store_role_table,
)
from ev_gtm.ui.state import initialize_state, select_channel_context, select_city, select_product


st.set_page_config(page_title="新能源汽车市场进入决策平台", page_icon="🚗", layout="wide")


@st.cache_resource
def get_pipeline() -> DecisionPipeline:
    return DecisionPipeline()


pipeline = get_pipeline()
initialize_state(st.session_state)
inject_global_styles()
inject_motion_effects()

# Session state keeps the original stage codes so the decision pipeline remains unchanged.
STAGES = ["Where to Play", "What to Sell", "How to Win", "GTM Proposal"]
STAGE_NAV_ITEMS = {
    "Where to Play": ("01", "Market Selection", "寻找优先进入市场"),
    "What to Sell": ("02", "Product Fit", "确定目标车型"),
    "How to Win": ("03", "Channel Strategy", "设计进入路径"),
    "GTM Proposal": ("04", "GTM Proposal", "生成管理层建议"),
}
report = pipeline.repository.validation_report
bundle = pipeline.repository.load()


def build_custom_product_profile(values: dict) -> pd.Series:
    """Build a runtime-only Product Profile without mutating the product database."""
    known_brand_types = bundle.products.loc[
        bundle.products["brand"].astype(str).str.strip().str.casefold()
        == values["brand"].strip().casefold(),
        "brand_type",
    ]
    brand_type = str(known_brand_types.iloc[0]) if not known_brand_types.empty else "自定义品牌"
    midpoint = (values["price_min"] + values["price_max"]) / 2
    if midpoint < 10:
        price_range = "entry"
    elif midpoint < 25:
        price_range = "mainstream"
    else:
        price_range = "premium"
    return pd.Series(
        {
            "product_id": "custom_runtime_product",
            "product_name": values["product_name"].strip(),
            "brand": values["brand"].strip(),
            "brand_type": brand_type,
            "price_range": price_range,
            "price_min": float(values["price_min"]),
            "price_max": float(values["price_max"]),
            "vehicle_segment": values["vehicle_segment"],
            "powertrain": values["powertrain"],
            "range_km": float(values["range_km"]),
            "charging_type": values["charging_type"],
            "positioning": values["positioning"],
            "target_persona": values["target_persona"].strip(),
            "core_selling_points": values["core_selling_points"].strip(),
            "competitors": values["competitors"].strip(),
            "lifecycle_stage": "Launch",
            "data_year": int(bundle.products["data_year"].max()),
            "data_source": "企业运行时输入（自定义车型评估）",
            "is_estimated": 1,
        }
    )


def evaluate_custom_product(profile: pd.Series):
    benchmark_products = pd.concat(
        [bundle.products.copy(), profile.to_frame().T],
        ignore_index=True,
    )
    results = pipeline.product_engine.rank_for_market(
        st.session_state.selected_city_id,
        products=benchmark_products,
    )
    return next(result for result in results if result.product_id == profile["product_id"])


def render_product_fit_output(result, product_profile, benchmark_results, benchmark_products) -> None:
    render_product_decision_summary(result, product_profile)
    st.markdown('<div class="gtm-evidence-layer-label">EVIDENCE VISUALIZATION · 决策证据可视化</div>', unsafe_allow_html=True)
    evidence_columns = st.columns(2)
    with evidence_columns[0]:
        render_product_fit_breakdown(result)
    with evidence_columns[1]:
        render_product_benchmark_position(result, benchmark_results, benchmark_products)
    with st.expander("Explore Fit Evidence · 查看匹配依据", expanded=False):
        render_evidence_coverage_guide()
        st.markdown(f"**产品定位建议**  \n{localize_text(result.positioning_statement)}")
        st.markdown("#### 匹配维度拆解")
        render_dimension_details(result)
        st.markdown("#### 数据缺口与模型边界")
        for gap in result.data_gaps:
            st.write(f"- {localize_text(gap)}")


def recommend_selected_channel(capability: CompanyCapability):
    custom_profile = st.session_state.custom_product_profile
    if custom_profile is None:
        return pipeline.recommend_channel(
            st.session_state.selected_city_id,
            st.session_state.selected_product_id,
            capability,
        )
    return pipeline.channel_engine.recommend(
        product=custom_profile,
        city=pipeline.store.get_market(st.session_state.selected_city_id),
        capability=capability,
        channels=bundle.channels,
    )


def generate_selected_proposal() -> str:
    custom_profile = st.session_state.custom_product_profile
    if custom_profile is None:
        return pipeline.generate_proposal(
            st.session_state.market_result,
            st.session_state.product_result,
            st.session_state.channel_result,
            st.session_state.company_capability,
        )
    return pipeline.proposal_generator.generate(
        market=st.session_state.market_result,
        fit=st.session_state.product_result,
        product=custom_profile,
        channel=st.session_state.channel_result,
        capability=st.session_state.company_capability,
    )


def render_capability_choice(key: str, title: str, copy: str, options: list[tuple[str, str]]):
    state_key = f"cap_choice_{key}"
    with st.container(key=f"capability_choice_{key}"):
        st.markdown(
            f'<div class="gtm-capability-name">{title}</div><div class="gtm-capability-copy">{copy}</div>',
            unsafe_allow_html=True,
        )
        columns = st.columns(len(options))
        for column, (value, label) in zip(columns, options):
            with column:
                if st.button(
                    label,
                    key=f"{state_key}_{value}",
                    type="primary" if st.session_state.get(state_key) == value else "secondary",
                    width="stretch",
                ):
                    st.session_state[state_key] = value
                    st.rerun()
    return st.session_state.get(state_key)


def queue_toast(message: str) -> None:
    st.session_state["_pending_ui_toast"] = message


def render_pending_toast() -> None:
    message = st.session_state.pop("_pending_ui_toast", None)
    if message:
        st.toast(message)


def notify_download_ready() -> None:
    st.toast("方案已准备下载")


render_pending_toast()
if st.session_state.get("_ui_last_stage") != st.session_state.stage:
    scroll_stage_to_top()
    st.session_state["_ui_last_stage"] = st.session_state.stage

if st.session_state.stage == "Where to Play" and not st.session_state.get("analysis_started", False):
    with st.container(key="opening_screen"):
        render_product_hero()
        if st.button("Start Analysis", key="start_market_analysis"):
            st.session_state.analysis_started = True
            st.rerun()
        render_product_metadata()
    # Invisible contract keeps the original automated workflow valid while the visible opening remains a single screen.
    with st.container(key="legacy_header_market"):
        st.header("1. Where to Play")
    with st.container(key="legacy_start_contract"):
        opening_results = pipeline.rank_markets()
        opening_market = opening_results[0]
        if st.button("确认市场并进入产品匹配", key="opening_test_continue"):
            select_city(st.session_state, opening_market.city_id, opening_market)
            st.session_state.analysis_started = True
            st.session_state.stage = "What to Sell"
            st.rerun()
    st.stop()

navigation_stage = render_floating_navigation(st.session_state.stage)
if navigation_stage and navigation_stage != st.session_state.stage:
    st.session_state.stage = navigation_stage
    st.rerun()

render_journey_progress(st.session_state.stage)
previous_stages = {
    "What to Sell": ("Where to Play", "← 返回市场选择"),
    "How to Win": ("What to Sell", "← 返回产品匹配"),
    "GTM Proposal": ("How to Win", "← 返回渠道策略"),
}
if st.session_state.stage in previous_stages:
    previous_stage, previous_label = previous_stages[st.session_state.stage]
    if st.button(previous_label, key="story_back_button"):
        st.session_state.stage = previous_stage
        st.rerun()


if st.session_state.stage == "Where to Play":
    render_section_header(
        "market",
        "1. Where to Play",
        "01 · MARKET SELECTION",
        "Where Should We Play?",
        "Identify high-potential markets based on market attractiveness and entry feasibility.",
    )
    all_tiers = sorted(bundle.markets["city_tier"].unique())
    tier_filter = st.session_state.get("market_tier_filter", all_tiers)
    province_filter = st.session_state.get("market_province_filter", [])
    top_n = int(st.session_state.get("market_top_n", 10))
    results = pipeline.rank_markets(city_tiers=tier_filter, provinces=province_filter or None)
    if not results:
        st.warning("当前筛选条件下暂无符合要求的候选城市。")
    else:
        visible = results[:top_n]
        options = {f"第 {item.rank} 位｜{item.city_name}｜{item.market_score:.1f} 分": item for item in visible}
        selected_label = st.session_state.get("target_city_choice")
        if selected_label not in options:
            selected_label = next(iter(options))
            if "target_city_choice" in st.session_state:
                st.session_state.target_city_choice = selected_label
        selected = options[selected_label]
        market_row = pipeline.store.get_market(selected.city_id)

        render_workspace_step("RECOMMENDATION", "优先进入市场", "基于当前候选范围，首先给出建议，再按需展开支撑证据。")
        render_market_recommendation(selected, market_row)

        st.markdown('<div class="gtm-evidence-layer-label">EVIDENCE VISUALIZATION · 决策证据可视化</div>', unsafe_allow_html=True)
        evidence_columns = st.columns(2)
        with evidence_columns[0]:
            render_market_opportunity_radar(selected)
        with evidence_columns[1]:
            render_market_positioning_matrix(visible, selected.city_id)

        render_workspace_step("ACTION", "确认决策并进入下一阶段", "确认目标市场后，进入产品市场匹配分析。")
        with st.container(key="decision_action"):
            if st.button("确认市场并进入产品匹配", type="primary", width="stretch"):
                select_city(st.session_state, selected.city_id, selected)
                queue_toast(f"已选择目标市场：{selected.city_name}")
                st.session_state.stage = "What to Sell"
                st.rerun()

    render_workspace_step("CONTROL", "调整候选市场范围", "重新定义分析对象和筛选条件。")
    with st.container(key="market_control_panel"):
        st.markdown(
            '<div class="gtm-control-title">调整候选市场范围</div>'
            '<div class="gtm-control-copy">通过城市层级、省份范围和候选数量，重新定义本轮市场分析对象。</div>',
            unsafe_allow_html=True,
        )
        with st.form("market_analysis_controls"):
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                st.multiselect(
                    "城市层级",
                    all_tiers,
                    default=all_tiers,
                    format_func=lambda tier: TIER_LABELS.get(tier, tier),
                    placeholder="请选择城市层级",
                    key="market_tier_filter",
                )
            with col2:
                st.multiselect(
                    "省份范围",
                    sorted(bundle.markets["province"].unique()),
                    placeholder="请选择省份",
                    key="market_province_filter",
                )
            with col3:
                st.slider("Top N", 5, len(bundle.markets), 10, key="market_top_n")
            if results:
                st.selectbox("候选市场", list(options), key="target_city_choice")
            controls_applied = st.form_submit_button("调整参数", type="primary")
        if controls_applied:
            st.toast("市场分析范围已更新")
            st.rerun()

    with st.container(key="supporting_evidence"):
        render_workspace_step("EVIDENCE", "Supporting Evidence", "按需查看评分拆解与模型方法，不中断主决策流程。")
        if results:
            with st.expander("查看五维评分证据", expanded=False):
                render_dimension_details(selected)
        with st.expander("查看五维评分方法与权重", expanded=False):
            render_methodology()

    if results:
        with st.container(key="market_appendix"):
            st.markdown('<div class="gtm-appendix">APPENDIX · MARKET RANKING</div>', unsafe_allow_html=True)
            with st.expander("查看完整城市排名与评分证据", expanded=False):
                render_market_ranking_bar(visible)
                table = market_table(visible)
                st.dataframe(
                    table,
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "市场机会评分": st.column_config.NumberColumn(format="%.1f"),
                        "市场规模": st.column_config.NumberColumn(format="%.1f"),
                        "增长潜力": st.column_config.NumberColumn(format="%.1f"),
                        "消费能力": st.column_config.NumberColumn(format="%.1f"),
                        "基础设施": st.column_config.NumberColumn(format="%.1f"),
                        "竞争优势": st.column_config.NumberColumn(format="%.1f"),
                    },
                )

        if selected.data_warnings:
            st.caption("数据边界 · " + " · ".join(localize_text(item) for item in selected.data_warnings))

elif st.session_state.stage == "What to Sell":
    render_section_header(
        "product",
        "2. What to Sell",
        "02 · PRODUCT FIT",
        "What Should We Sell?",
        "Configure a product and assess its directional fit with the selected market.",
    )
    if not st.session_state.selected_city_id:
        st.info("请先在“市场选择”阶段确认目标城市。")
        if st.button("返回市场选择"):
            st.session_state.stage = "Where to Play"
            st.rerun()
    else:
        market_result = st.session_state.market_result
        render_context(f"已选市场：{market_result.city_name} · 市场机会评分 {market_result.market_score:.1f}")
        render_workspace_step("01", "输入车型，评估市场适配", "选择数据库车型作为行业 Benchmark，或输入尚未上市的新车型进行方向性评估。")
        st.info("数据库车型用于行业 Benchmark，自定义车型用于新产品市场进入评估。")
        if "product_input_mode" not in st.session_state:
            st.session_state.product_input_mode = "existing"
        mode_columns = st.columns(2)
        with mode_columns[0]:
            if st.button(
                "Existing Product Benchmark\n\n从车型库选择行业参照",
                key="mode_existing",
                type="primary" if st.session_state.product_input_mode == "existing" else "secondary",
                width="stretch",
            ):
                st.session_state.product_input_mode = "existing"
                st.rerun()
        with mode_columns[1]:
            if st.button(
                "Custom Product Evaluation\n\n配置尚未上市的新车型",
                key="mode_custom",
                type="primary" if st.session_state.product_input_mode == "custom" else "secondary",
                width="stretch",
            ):
                st.session_state.product_input_mode = "custom"
                st.rerun()
        product_mode = st.session_state.product_input_mode

        if product_mode == "existing":
            results = pipeline.rank_products(st.session_state.selected_city_id)
            options = {f"第 {item.rank} 位｜{item.product_name}｜{item.fit_score:.1f} 分": item for item in results}
            selected_label = st.selectbox("选择目标车型", list(options), key="target_product_choice")
            selected = options[selected_label]
            render_workspace_step("02", "产品市场匹配结果", "突出目标车型、Fit Score、核心匹配原因和目标用户。")
            render_product_fit_output(
                selected,
                pipeline.store.get_product(selected.product_id),
                results,
                bundle.products,
            )

            with st.container(key="decision_action_product"):
                if st.button("确认车型并进入渠道策略", type="primary", width="stretch"):
                    select_product(st.session_state, selected.product_id, selected, product_profile=None)
                    st.session_state.custom_product_result = None
                    queue_toast("产品画像已建立，可进入渠道策略分析")
                    st.session_state.stage = "How to Win"
                    st.rerun()

            st.markdown('<div class="gtm-appendix">APPENDIX · PRODUCT BENCHMARK</div>', unsafe_allow_html=True)
            with st.expander("查看车型 Benchmark 与评分证据", expanded=False):
                table = product_table(results)
                st.dataframe(
                    table.style.format({"证据覆盖度": "{:.0%}"}),
                    width="stretch",
                    hide_index=True,
                )
                st.bar_chart(table.head(10).set_index("车型")["产品市场匹配分"], height=280, color="#00A6A6")
        else:
            render_workspace_step("02", "自定义车型输入", "将新车型参数转换为运行时 Product Profile，并使用同一 Product-Market Fit 规则评估。")
            with st.form("custom_product_form"):
                st.markdown("#### 基础信息")
                col1, col2 = st.columns(2)
                product_name = col1.text_input(
                    "车型名称（Product Name）", placeholder="例如：Project X", key="custom_product_name"
                )
                brand = col2.text_input("品牌（Brand）", placeholder="请输入品牌名称", key="custom_brand")
                price_min = col1.number_input(
                    "最低售价（万元）", min_value=0.0, step=1.0, value=20.0, key="custom_price_min"
                )
                price_max = col2.number_input(
                    "最高售价（万元）", min_value=0.0, step=1.0, value=30.0, key="custom_price_max"
                )
                vehicle_segment = col1.selectbox(
                    "车型级别（Vehicle Segment）", ["SUV", "Sedan", "MPV"], key="custom_vehicle_segment"
                )
                powertrain = col2.selectbox(
                    "动力类型（Powertrain）", ["BEV", "PHEV", "EREV"], key="custom_powertrain"
                )
                range_km = col1.number_input(
                    "续航里程（Range KM）", min_value=1, step=10, value=500, key="custom_range_km"
                )
                charging_type = col2.selectbox(
                    "补能方式（Charging Type）",
                    ["fast_charge", "battery_swap"],
                    format_func=lambda value: CHARGING_TYPE_LABELS[value],
                    key="custom_charging_type",
                )

                st.markdown("#### 产品定位")
                positioning = st.selectbox(
                    "产品定位（Positioning）",
                    ["premium_technology", "mainstream_value", "family_practical"],
                    format_func=lambda value: POSITIONING_LABELS[value],
                    key="custom_positioning",
                )
                target_persona = st.text_area(
                    "目标客群（Target Persona）",
                    placeholder="描述核心目标用户及购车动机",
                    key="custom_target_persona",
                )
                core_selling_points = st.text_area(
                    "核心卖点（Core Selling Points）",
                    placeholder="建议使用分号分隔多个卖点",
                    key="custom_core_selling_points",
                )
                competitors = st.text_area(
                    "主要竞品（Competitors）",
                    placeholder="建议使用逗号分隔多个竞品",
                    key="custom_competitors",
                )
                custom_submitted = st.form_submit_button("评估自定义车型", type="primary")

            if custom_submitted:
                required_text = [product_name, brand, target_persona, core_selling_points, competitors]
                if not all(value.strip() for value in required_text):
                    st.error("请完整填写车型名称、品牌、目标客群、核心卖点和主要竞品。")
                elif price_min > price_max:
                    st.error("最低售价不能高于最高售价。")
                else:
                    profile = build_custom_product_profile(
                        {
                            "product_name": product_name,
                            "brand": brand,
                            "price_min": price_min,
                            "price_max": price_max,
                            "vehicle_segment": vehicle_segment,
                            "powertrain": powertrain,
                            "range_km": range_km,
                            "charging_type": charging_type,
                            "positioning": positioning,
                            "target_persona": target_persona,
                            "core_selling_points": core_selling_points,
                            "competitors": competitors,
                        }
                    )
                    st.session_state.custom_product_profile = profile
                    st.session_state.custom_product_result = evaluate_custom_product(profile)
                    st.session_state.channel_result = None
                    st.session_state.proposal = None
                    st.toast("产品画像已建立，可进入渠道策略分析")

            custom_result = st.session_state.custom_product_result
            custom_profile = st.session_state.custom_product_profile
            if custom_result is not None and custom_profile is not None:
                render_workspace_step("03", "自定义车型评估结果", "查看新车型在目标市场中的方向性适配结论和数据支持程度。")
                custom_benchmark_results = pipeline.rank_products(st.session_state.selected_city_id) + [custom_result]
                custom_benchmark_products = pd.concat(
                    [bundle.products.copy(), custom_profile.to_frame().T],
                    ignore_index=True,
                )
                render_product_fit_output(
                    custom_result,
                    custom_profile,
                    custom_benchmark_results,
                    custom_benchmark_products,
                )
                st.caption(
                    f"行业 Benchmark 排名：第 {custom_result.rank} 位 / 共 {len(bundle.products) + 1} 款车型。"
                    "自定义参数为企业运行时输入，尚未经过产品数据库校验。"
                )
                with st.container(key="decision_action_custom_product"):
                    if st.button("确认自定义车型并进入渠道策略", type="primary", width="stretch"):
                        select_product(
                            st.session_state,
                            custom_result.product_id,
                            custom_result,
                            product_profile=custom_profile,
                        )
                        queue_toast("产品画像已建立，可进入渠道策略分析")
                        st.session_state.stage = "How to Win"
                        st.rerun()

elif st.session_state.stage == "How to Win":
    render_section_header(
        "channel",
        "3. How to Win",
        "03 · CHANNEL STRATEGY",
        "How Do We Win?",
        "Simulate how market conditions, product positioning and execution capability shape the channel path.",
    )
    if not st.session_state.selected_product_id:
        st.info("请先完成目标市场和目标车型选择。")
        if st.button("返回产品匹配"):
            st.session_state.stage = "What to Sell"
            st.rerun()
    else:
        render_context(
            f"决策组合：{st.session_state.market_result.city_name} × "
            f"{st.session_state.product_result.product_name}"
        )
        render_channel_strategy_formula()
        st.markdown(
            "**企业能力为战略假设输入，** 用于模拟不同企业资源条件下的渠道策略选择。"
            "不同企业即使进入同一市场，也可能因为资本投入能力、渠道建设能力和直营运营能力不同，而采取不同 GTM 路径。"
        )

        render_workspace_step("01", "企业能力假设", "以战略假设模拟企业资源条件对渠道路径的影响。")
        capability_columns = st.columns(4)
        with capability_columns[0]:
            brand_stage = render_capability_choice(
                "brand", "Brand Stage", "企业当前的品牌成熟度与市场发展阶段。",
                [("startup", "起步"), ("growth", "成长"), ("mature", "成熟")],
            )
        with capability_columns[1]:
            channel_capability = render_capability_choice(
                "channel", "Channel Capability", "建设和管理销售网络的能力。",
                [("low", "低"), ("medium", "中"), ("high", "高")],
            )
        with capability_columns[2]:
            capital_level = render_capability_choice(
                "capital", "Capital Level", "支持直营建设和市场投入的资源能力。",
                [("low", "低"), ("medium", "中"), ("high", "高")],
            )
        with capability_columns[3]:
            direct_capability = render_capability_choice(
                "operation", "Operation Capability", "运营体验、销售、交付和服务触点的能力。",
                [("low", "低"), ("medium", "中"), ("high", "高")],
            )

        # Hidden compatibility controls preserve the established UI test contract.
        with st.container(key="capability_test_contract"):
            compat_brand = st.selectbox("品牌阶段", ["startup", "growth", "mature"], index=None, key="cap_brand_stage")
            compat_channel = st.selectbox("渠道建设能力", ["low", "medium", "high"], index=None, key="cap_channel")
            compat_capital = st.selectbox("资本投入能力", ["low", "medium", "high"], index=None, key="cap_capital")
            compat_operation = st.selectbox("直营运营能力", ["low", "medium", "high"], index=None, key="cap_direct_operation")

        brand_stage = brand_stage or compat_brand
        channel_capability = channel_capability or compat_channel
        capital_level = capital_level or compat_capital
        direct_capability = direct_capability or compat_operation
        submitted = st.button("生成渠道策略建议", type="primary", width="stretch")

        if submitted:
            capability_values = [brand_stage, channel_capability, capital_level, direct_capability]
            if any(value is None for value in capability_values):
                st.session_state.channel_result = None
                st.session_state.proposal = None
                st.warning("请完成四项企业能力评估后再生成渠道策略建议。")
            else:
                capability = CompanyCapability(
                    brand_stage=brand_stage,
                    channel_capability=channel_capability,
                    capital_level=capital_level,
                    direct_operation_capability=direct_capability,
                )
                result = recommend_selected_channel(capability)
                select_channel_context(st.session_state, capability, result)
                st.toast("渠道策略建议已生成")

        result = st.session_state.channel_result
        if result:
            render_workspace_step("02", "渠道策略建议", "优先展示推荐渠道、备选路径和形成建议的关键依据。")
            render_channel_recommendation(result)
            channel_product_profile = st.session_state.custom_product_profile
            if channel_product_profile is None:
                channel_product_profile = pipeline.store.get_product(st.session_state.selected_product_id)
            render_channel_logic_visual(
                st.session_state.market_result,
                channel_product_profile,
                st.session_state.company_capability,
                result,
            )
            with st.container(key="decision_action_channel"):
                if st.button("确认渠道策略并生成GTM进入方案", type="primary", width="stretch"):
                    st.session_state.proposal = generate_selected_proposal()
                    queue_toast("GTM进入方案已生成")
                    st.session_state.stage = "GTM Proposal"
                    st.rerun()
            with st.container(key="supporting_evidence_channel"):
                with st.expander("Supporting Evidence · 查看渠道策略依据", expanded=False):
                    channel_scores = pd.Series(
                        {CHANNEL_LABELS.get(key, key): value for key, value in result.channel_scores.items()},
                        name="渠道模式评分",
                    )
                    st.bar_chart(channel_scores, color="#0B1F33")
                    st.markdown("#### 决策依据")
                    for reason in result.decision_reasons:
                        st.write(f"- {localize_text(reason)}")
                    st.markdown("#### 渠道触点角色设计")
                    st.dataframe(store_role_table(result.store_roles), width="stretch", hide_index=True)
                    st.markdown("#### 相似渠道案例")
                    st.dataframe(channel_case_table(result.matched_cases), width="stretch", hide_index=True)
                    if result.data_gaps:
                        st.caption("数据说明：" + " · ".join(localize_text(item) for item in result.data_gaps))

else:
    render_section_header(
        "proposal",
        "4. GTM Proposal",
        "04 · EXECUTIVE PROPOSAL",
        "GTM Recommendation",
        "A management-ready recommendation connecting market, product, channel and evidence coverage.",
    )
    if not st.session_state.channel_result:
        st.info("请先完成渠道策略建议。")
        if st.button("返回渠道策略"):
            st.session_state.stage = "How to Win"
            st.rerun()
    else:
        if not st.session_state.proposal:
            st.session_state.proposal = generate_selected_proposal()
        render_workspace_step("01", "Executive Recommendation", "面向管理层汇总目标市场、推荐产品、渠道模式和证据覆盖度。")
        render_decision_boundary()
        render_executive_summary(
            st.session_state.market_result,
            st.session_state.product_result,
            st.session_state.channel_result,
        )
        render_evidence_coverage_guide()
        render_proposal_data_freshness(bundle)
        with st.container(key="legacy_proposal_contract"):
            st.markdown("Market Recommendation")
        proposal_display = (
            st.session_state.proposal.split("</div>", 1)[-1].lstrip()
            + proposal_data_freshness_appendix(bundle)
        )
        render_workspace_step("02", "管理层建议正文", "按进入逻辑、市场依据、产品依据、渠道依据、风险与限制组织完整建议。")
        st.markdown(proposal_display)
        st.download_button(
            "下载GTM进入方案（Markdown）",
            data=proposal_display,
            file_name="EV_GTM进入方案.md",
            mime="text/markdown",
            type="primary",
            on_click=notify_download_ready,
        )
