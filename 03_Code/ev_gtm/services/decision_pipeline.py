from typing import List, Optional

from ..data.loaders import DataRepository
from ..data.repositories import GTMDataStore
from ..domain.models import CompanyCapability
from ..domain.results import ChannelRecommendation, MarketResult, ProductFitResult
from ..engines.channel_strategy import ChannelStrategyEngine
from ..engines.market_ranking import MarketRankingEngine
from ..engines.product_market_fit import ProductMarketFitEngine
from ..engines.proposal_generator import ProposalGenerator


class DecisionPipeline:
    """Application service for the complete MVP decision chain."""

    def __init__(self, repository: Optional[DataRepository] = None) -> None:
        self.repository = repository or DataRepository()
        self.store = GTMDataStore(self.repository)
        self.market_engine = MarketRankingEngine(self.repository)
        self.product_engine = ProductMarketFitEngine(self.repository)
        self.channel_engine = ChannelStrategyEngine(self.repository)
        self.proposal_generator = ProposalGenerator()

    def rank_markets(
        self,
        city_tiers: Optional[List[str]] = None,
        provinces: Optional[List[str]] = None,
    ) -> List[MarketResult]:
        return self.market_engine.rank(city_tiers=city_tiers, provinces=provinces)

    def rank_products(self, city_id: str) -> List[ProductFitResult]:
        return self.product_engine.rank_for_market(city_id)

    def recommend_channel(
        self,
        city_id: str,
        product_id: str,
        capability: CompanyCapability,
    ) -> ChannelRecommendation:
        return self.channel_engine.recommend(
            product=self.store.get_product(product_id),
            city=self.store.get_market(city_id),
            capability=capability,
            channels=self.store.bundle.channels,
        )

    def generate_proposal(
        self,
        market_result: MarketResult,
        product_result: ProductFitResult,
        channel_result: ChannelRecommendation,
        capability: CompanyCapability,
    ) -> str:
        return self.proposal_generator.generate(
            market=market_result,
            fit=product_result,
            product=self.store.get_product(product_result.product_id),
            channel=channel_result,
            capability=capability,
        )

