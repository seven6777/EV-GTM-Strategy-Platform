"""Evidence-only Plotly visualizations for the EV GTM decision workflow."""

from typing import Iterable

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


DIMENSION_LABELS = {
    "market_size": "市场规模",
    "growth_potential": "增长潜力",
    "consumer_affordability": "消费能力",
    "infrastructure_readiness": "基础设施",
    "competition_advantage": "竞争优势",
    "price_fit": "价格匹配",
    "user_fit": "用户匹配",
    "usage_fit": "使用场景匹配",
    "competitive_fit": "竞争匹配",
}

NAVY = "#0B1F33"
CYAN = "#18AEB9"
SOFT_BLUE = "#5B8DEF"
MUTED = "#64748B"
GRID = "rgba(100,116,139,0.16)"
PANEL = "rgba(255,255,255,0)"


def _base_layout(height: int, margin=None) -> dict:
    return {
        "height": height,
        "margin": margin or {"l": 48, "r": 24, "t": 28, "b": 42},
        "paper_bgcolor": PANEL,
        "plot_bgcolor": PANEL,
        "font": {"family": "Arial, sans-serif", "color": NAVY, "size": 12},
        "hoverlabel": {"bgcolor": "#FFFFFF", "bordercolor": "#DCE5EC", "font": {"color": NAVY}},
        "showlegend": False,
    }


def _chart_config() -> dict:
    return {"displayModeBar": False, "responsive": True, "scrollZoom": False}


def render_market_opportunity_radar(result) -> None:
    keys = [
        "market_size",
        "growth_potential",
        "consumer_affordability",
        "infrastructure_readiness",
        "competition_advantage",
    ]
    labels = [DIMENSION_LABELS[key] for key in keys]
    values = [float(result.dimensions[key].score) for key in keys]
    fig = go.Figure(
        go.Scatterpolar(
            r=values + [values[0]],
            theta=labels + [labels[0]],
            mode="lines+markers",
            fill="toself",
            line={"color": CYAN, "width": 2},
            marker={"color": NAVY, "size": 6},
            fillcolor="rgba(24,174,185,0.12)",
            hovertemplate="%{theta}<br>评分 %{r:.1f}<extra></extra>",
        )
    )
    layout = _base_layout(340, {"l": 54, "r": 54, "t": 26, "b": 28})
    layout["polar"] = {
        "bgcolor": PANEL,
        "radialaxis": {"range": [0, 100], "tickvals": [25, 50, 75, 100], "gridcolor": GRID, "linecolor": GRID},
        "angularaxis": {"gridcolor": GRID, "linecolor": GRID},
    }
    fig.update_layout(**layout)
    _render_panel(
        "市场机会评分拆解",
        "该图展示系统推荐市场的评分结构，用于解释市场优势与潜在短板。",
        fig,
        "market_radar",
    )


def render_market_positioning_matrix(results: Iterable, selected_city_id: str) -> None:
    results = list(results)
    regular = [item for item in results if item.city_id != selected_city_id]
    selected = next(item for item in results if item.city_id == selected_city_id)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=[float(item.dimensions["infrastructure_readiness"].score) for item in regular],
            y=[float(item.market_score) for item in regular],
            mode="markers+text",
            text=[item.city_name for item in regular],
            textposition="top center",
            textfont={"size": 9, "color": MUTED},
            marker={"size": 10, "color": "rgba(91,141,239,0.42)", "line": {"color": "#FFFFFF", "width": 1}},
            customdata=[
                [
                    item.city_name,
                    item.dimensions["market_size"].score,
                    item.dimensions["growth_potential"].score,
                    item.dimensions["competition_advantage"].score,
                ]
                for item in regular
            ],
            hovertemplate=(
                "%{customdata[0]}<br>综合评分 %{y:.1f}<br>进入可行性 %{x:.1f}"
                "<br>市场规模 %{customdata[1]:.1f}<br>增长潜力 %{customdata[2]:.1f}"
                "<br>竞争优势 %{customdata[3]:.1f}<extra></extra>"
            ),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[float(selected.dimensions["infrastructure_readiness"].score)],
            y=[float(selected.market_score)],
            mode="markers+text",
            text=[selected.city_name],
            textposition="top center",
            textfont={"size": 11, "color": NAVY},
            marker={"size": 19, "color": CYAN, "line": {"color": "#FFFFFF", "width": 2}},
            customdata=[[selected.city_name, selected.dimensions["market_size"].score, selected.dimensions["growth_potential"].score, selected.dimensions["competition_advantage"].score]],
            hovertemplate=(
                "%{customdata[0]} · 推荐市场<br>综合评分 %{y:.1f}<br>进入可行性 %{x:.1f}"
                "<br>市场规模 %{customdata[1]:.1f}<br>增长潜力 %{customdata[2]:.1f}"
                "<br>竞争优势 %{customdata[3]:.1f}<extra></extra>"
            ),
        )
    )
    layout = _base_layout(340)
    layout.update(
        xaxis={"title": "进入可行性（基础设施评分）", "range": [0, 105], "gridcolor": GRID, "zeroline": False},
        yaxis={"title": "市场机会评分", "range": [0, 105], "gridcolor": GRID, "zeroline": False},
    )
    fig.update_layout(**layout)
    _render_panel(
        "候选市场战略定位",
        "帮助识别高机会、高可进入性的优先市场。横轴直接使用现有基础设施维度评分。",
        fig,
        "market_matrix",
    )


def render_market_ranking_bar(results: Iterable) -> None:
    top_results = list(results)[:10]
    ordered = list(reversed(top_results))
    colors = [CYAN if item.rank == 1 else "rgba(91,141,239,0.48)" for item in ordered]
    fig = go.Figure(
        go.Bar(
            x=[float(item.market_score) for item in ordered],
            y=[item.city_name for item in ordered],
            orientation="h",
            marker={"color": colors},
            text=[f"{item.market_score:.1f}" for item in ordered],
            textposition="outside",
            hovertemplate="%{y}<br>市场机会评分 %{x:.1f}<extra></extra>",
        )
    )
    layout = _base_layout(360, {"l": 68, "r": 44, "t": 20, "b": 38})
    layout.update(
        xaxis={"title": "市场机会评分", "range": [0, 105], "gridcolor": GRID, "zeroline": False},
        yaxis={"title": None, "gridcolor": "rgba(0,0,0,0)"},
    )
    fig.update_layout(**layout)
    _render_panel("Top 10 市场机会排序", "推荐城市使用Cyan高亮，完整评分证据保留在下方表格。", fig, "market_ranking")


def render_product_fit_breakdown(result) -> None:
    dimensions = list(result.dimensions.items())
    labels = [DIMENSION_LABELS.get(key, dimension.name) for key, dimension in dimensions]
    values = [float(dimension.score) for _, dimension in dimensions]
    ordered = list(reversed(list(zip(labels, values))))
    fig = go.Figure(
        go.Bar(
            x=[value for _, value in ordered],
            y=[label for label, _ in ordered],
            orientation="h",
            marker={"color": [CYAN if value == max(values) else "rgba(91,141,239,0.5)" for _, value in ordered]},
            text=[f"{value:.1f}" for _, value in ordered],
            textposition="outside",
            hovertemplate="%{y}<br>匹配分 %{x:.1f}<extra></extra>",
        )
    )
    layout = _base_layout(310, {"l": 90, "r": 42, "t": 18, "b": 38})
    layout.update(
        xaxis={"title": "匹配分", "range": [0, 105], "gridcolor": GRID, "zeroline": False},
        yaxis={"title": None, "gridcolor": "rgba(0,0,0,0)"},
    )
    fig.update_layout(**layout)
    _render_panel("产品匹配度拆解", "仅展示Engine 2已有维度，解释当前Fit Score的结构。", fig, "product_fit_breakdown")


def render_product_benchmark_position(selected_result, results: Iterable, products: pd.DataFrame) -> None:
    price_map = {
        str(row["product_id"]): (float(row["price_min"]) + float(row["price_max"])) / 2
        for _, row in products.iterrows()
    }
    rows = [item for item in results if str(item.product_id) in price_map]
    regular = [item for item in rows if item.product_id != selected_result.product_id]
    selected_price = price_map[str(selected_result.product_id)]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=[price_map[str(item.product_id)] for item in regular],
            y=[float(item.fit_score) for item in regular],
            mode="markers",
            marker={"size": 10, "color": "rgba(91,141,239,0.42)", "line": {"color": "#FFFFFF", "width": 1}},
            customdata=[[item.product_name, item.brand] for item in regular],
            hovertemplate="%{customdata[0]} · %{customdata[1]}<br>价格中位数 %{x:.1f} 万元<br>Fit Score %{y:.1f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[selected_price],
            y=[float(selected_result.fit_score)],
            mode="markers+text",
            text=[selected_result.product_name],
            textposition="top center",
            textfont={"size": 10, "color": NAVY},
            marker={"size": 19, "color": CYAN, "line": {"color": "#FFFFFF", "width": 2}},
            hovertemplate=f"{selected_result.product_name} · 推荐车型<br>价格中位数 %{{x:.1f}} 万元<br>Fit Score %{{y:.1f}}<extra></extra>",
        )
    )
    max_price = max(price_map.values()) if price_map else 50
    layout = _base_layout(310)
    layout.update(
        xaxis={"title": "价格中位数（万元）", "range": [0, max_price * 1.08], "gridcolor": GRID, "zeroline": False},
        yaxis={"title": "产品市场匹配分", "range": [0, 105], "gridcolor": GRID, "zeroline": False},
    )
    fig.update_layout(**layout)
    _render_panel("车型Benchmark定位", "以现有车型价格和Fit Score解释推荐车型在行业样本中的相对位置。", fig, "product_benchmark")


def _render_panel(title: str, copy: str, figure: go.Figure, key: str) -> None:
    with st.container(key=f"evidence_visualization_{key}"):
        st.markdown(
            f'<div class="gtm-chart-title">{title}</div><div class="gtm-chart-copy">{copy}</div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(figure, use_container_width=True, theme=None, config=_chart_config(), key=f"plotly_{key}")
