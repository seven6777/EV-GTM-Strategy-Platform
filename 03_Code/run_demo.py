from ev_gtm import DecisionPipeline
from ev_gtm.domain.models import CompanyCapability


def main() -> None:
    pipeline = DecisionPipeline()
    market = pipeline.rank_markets()[0]
    product = pipeline.rank_products(market.city_id)[0]
    capability = CompanyCapability(
        brand_stage="growth",
        channel_capability="medium",
        capital_level="medium",
        direct_operation_capability="medium",
    )
    channel = pipeline.recommend_channel(market.city_id, product.product_id, capability)
    print(pipeline.generate_proposal(market, product, channel, capability))


if __name__ == "__main__":
    main()

