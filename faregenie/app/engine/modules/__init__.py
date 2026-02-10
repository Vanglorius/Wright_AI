"""Analysis modules for the FareGenie pipeline."""

from faregenie.app.engine.modules.hidden_route import HiddenRouteModule
from faregenie.app.engine.modules.manipulation import ManipulationModule
from faregenie.app.engine.modules.geo_pricing import GeoPricingModule
from faregenie.app.engine.modules.timing import TimingModule
from faregenie.app.engine.modules.fare_rules import FareRulesModule
from faregenie.app.engine.modules.ota_compare import OTACompareModule
from faregenie.app.engine.modules.price_watch import PriceWatchModule

ALL_MODULES = [
    HiddenRouteModule,
    ManipulationModule,
    GeoPricingModule,
    TimingModule,
    FareRulesModule,
    OTACompareModule,
    PriceWatchModule,
]

__all__ = [
    "HiddenRouteModule",
    "ManipulationModule",
    "GeoPricingModule",
    "TimingModule",
    "FareRulesModule",
    "OTACompareModule",
    "PriceWatchModule",
    "ALL_MODULES",
]
