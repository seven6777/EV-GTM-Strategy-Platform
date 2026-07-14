from typing import MutableMapping


DEFAULT_STATE = {
    "stage": "Where to Play",
    "selected_city_id": None,
    "market_result": None,
    "selected_product_id": None,
    "product_result": None,
    "custom_product_profile": None,
    "custom_product_result": None,
    "company_capability": None,
    "channel_result": None,
    "proposal": None,
}


def initialize_state(state: MutableMapping) -> None:
    for key, value in DEFAULT_STATE.items():
        if key not in state:
            state[key] = value


def select_city(state: MutableMapping, city_id: str, market_result: object) -> None:
    if state.get("selected_city_id") != city_id:
        state["selected_product_id"] = None
        state["product_result"] = None
        state["custom_product_profile"] = None
        state["custom_product_result"] = None
        state["company_capability"] = None
        state["channel_result"] = None
        state["proposal"] = None
    state["selected_city_id"] = city_id
    state["market_result"] = market_result


def select_product(
    state: MutableMapping,
    product_id: str,
    product_result: object,
    product_profile: object = None,
) -> None:
    if state.get("selected_product_id") != product_id:
        state["company_capability"] = None
        state["channel_result"] = None
        state["proposal"] = None
    state["selected_product_id"] = product_id
    state["product_result"] = product_result
    state["custom_product_profile"] = product_profile


def select_channel_context(state: MutableMapping, capability: object, channel_result: object) -> None:
    if state.get("company_capability") != capability:
        state["proposal"] = None
    state["company_capability"] = capability
    state["channel_result"] = channel_result
