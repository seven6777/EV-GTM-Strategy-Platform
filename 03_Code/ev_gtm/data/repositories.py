from typing import Optional

import pandas as pd

from .loaders import DataRepository


class GTMDataStore:
    def __init__(self, repository: Optional[DataRepository] = None) -> None:
        self.repository = repository or DataRepository()
        self.bundle = self.repository.load()

    def get_market(self, city_id: str) -> pd.Series:
        matches = self.bundle.markets[self.bundle.markets["city_id"] == city_id]
        if matches.empty:
            raise KeyError(f"未找到城市 {city_id}")
        return matches.iloc[0]

    def get_product(self, product_id: str) -> pd.Series:
        matches = self.bundle.products[self.bundle.products["product_id"] == product_id]
        if matches.empty:
            raise KeyError(f"未找到产品 {product_id}")
        return matches.iloc[0]

