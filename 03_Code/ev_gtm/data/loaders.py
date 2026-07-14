import json
from pathlib import Path
from typing import Optional

import pandas as pd

from ..domain.models import DataBundle
from .validators import ValidationReport, validate_data


class DataRepository:
    """Read-only access to the frozen MVP Excel data layer."""

    def __init__(self, project_root: Optional[Path] = None) -> None:
        self.project_root = Path(project_root) if project_root else Path(__file__).resolve().parents[3]
        self.data_dir = self.project_root / "02_Data"
        self.config_dir = self.project_root / "03_Code" / "config"
        self._bundle: Optional[DataBundle] = None
        self._validation_report: Optional[ValidationReport] = None

    @staticmethod
    def _read_table(path: Path, sheet_name: str) -> pd.DataFrame:
        frame = pd.read_excel(path, sheet_name=sheet_name, engine="openpyxl")
        frame.columns = [str(column).strip() for column in frame.columns]
        return frame.dropna(how="all").reset_index(drop=True)

    def load(self, force_reload: bool = False) -> DataBundle:
        if self._bundle is not None and not force_reload:
            return self._bundle
        markets = self._read_table(self.data_dir / "market_data.xlsx", "market_data")
        products = self._read_table(self.data_dir / "product_data.xlsx", "product_data")
        channels = self._read_table(self.data_dir / "channel_data.xlsx", "channel_data")
        report = validate_data(markets, products, channels)
        report.raise_for_errors()
        self._validation_report = report
        self._bundle = DataBundle(markets=markets, products=products, channels=channels)
        return self._bundle

    @property
    def validation_report(self) -> ValidationReport:
        if self._validation_report is None:
            self.load()
        return self._validation_report  # type: ignore[return-value]

    def load_config(self, filename: str) -> dict:
        path = self.config_dir / filename
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

