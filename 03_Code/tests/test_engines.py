import unittest

from ev_gtm import DecisionPipeline
from ev_gtm.domain.models import CompanyCapability


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pipeline = DecisionPipeline()

    def test_engine1_returns_explainable_ranking(self):
        results = self.pipeline.rank_markets()
        self.assertEqual(len(results), 30)
        self.assertEqual([item.rank for item in results], list(range(1, 31)))
        self.assertTrue(all(0 <= item.market_score <= 100 for item in results))
        self.assertEqual(
            set(results[0].dimensions),
            {
                "market_size",
                "growth_potential",
                "consumer_affordability",
                "infrastructure_readiness",
                "competition_advantage",
            },
        )
        weights = self.pipeline.market_engine.config["top_weights"]
        reconstructed = sum(results[0].dimensions[key].score * weight for key, weight in weights.items())
        self.assertAlmostEqual(results[0].market_score, reconstructed, places=1)

    def test_engine1_filter_does_not_change_city_score(self):
        full = {item.city_id: item.market_score for item in self.pipeline.rank_markets()}
        filtered = self.pipeline.rank_markets(city_tiers=["tier1"])
        self.assertTrue(filtered)
        for item in filtered:
            self.assertEqual(item.market_score, full[item.city_id])

    def test_engine2_returns_required_contract(self):
        city = self.pipeline.rank_markets()[0]
        results = self.pipeline.rank_products(city.city_id)
        self.assertEqual(len(results), 18)
        self.assertEqual(set(results[0].dimensions), {"price_fit", "user_fit", "usage_fit", "competitive_fit"})
        self.assertIn(results[0].confidence, {"high", "medium", "low"})
        self.assertGreater(results[0].evidence_coverage, 0)
        self.assertTrue(results[0].data_gaps)
        self.assertTrue(all(0 <= item.fit_score <= 100 for item in results))

    def test_engine2_price_fit_tracks_relative_purchasing_power(self):
        markets = self.pipeline.store.bundle.markets
        products = self.pipeline.store.bundle.products
        high_income_city = markets.loc[markets["income_per_capita"].idxmax(), "city_id"]
        low_income_city = markets.loc[markets["income_per_capita"].idxmin(), "city_id"]
        entry_product = products.loc[
            ((products["price_min"] + products["price_max"]) / 2).idxmin(), "product_id"
        ]
        premium_product = products.loc[
            ((products["price_min"] + products["price_max"]) / 2).idxmax(), "product_id"
        ]
        high_results = {item.product_id: item for item in self.pipeline.rank_products(high_income_city)}
        low_results = {item.product_id: item for item in self.pipeline.rank_products(low_income_city)}
        self.assertGreater(
            high_results[premium_product].dimensions["price_fit"].score,
            high_results[entry_product].dimensions["price_fit"].score,
        )
        self.assertGreater(
            low_results[entry_product].dimensions["price_fit"].score,
            low_results[premium_product].dimensions["price_fit"].score,
        )

    def test_engine3_strong_direct_capability_favors_direct_sales(self):
        market = next(item for item in self.pipeline.rank_markets() if item.city_tier == "tier1")
        product = next(
            item
            for item in self.pipeline.rank_products(market.city_id)
            if self.pipeline.store.get_product(item.product_id)["positioning"] == "premium_technology"
        )
        capability = CompanyCapability(
            brand_stage="growth",
            channel_capability="high",
            capital_level="high",
            direct_operation_capability="high",
        )
        result = self.pipeline.recommend_channel(market.city_id, product.product_id, capability)
        self.assertEqual(result.recommended_channel, "direct_sales")
        self.assertEqual(set(result.channel_scores), {"direct_sales", "dealer", "agent", "hybrid"})
        self.assertTrue(result.decision_reasons)
        self.assertTrue(result.matched_cases)

    def test_engine4_generates_complete_proposal(self):
        market = self.pipeline.rank_markets()[0]
        product = self.pipeline.rank_products(market.city_id)[0]
        capability = CompanyCapability("growth", "medium", "medium", "medium")
        channel = self.pipeline.recommend_channel(market.city_id, product.product_id, capability)
        proposal = self.pipeline.generate_proposal(market, product, channel, capability)
        for section in (
            "## 1. Market Recommendation",
            "## 2. Product Recommendation",
            "## 4. Channel Strategy",
            "## 5. GTM Action Plan",
            "## 6. Risk Analysis",
            "## 7. Data Gaps & Assumptions",
        ):
            self.assertIn(section, proposal)


if __name__ == "__main__":
    unittest.main()
