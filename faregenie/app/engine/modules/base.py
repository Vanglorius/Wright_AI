"""Abstract base class for analysis modules."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class AnalysisContext:
    """Accumulating context passed through the analysis pipeline.

    Each module appends its results to this context, enabling
    progressive context enrichment across the 7-module pipeline.
    """

    # Route parameters
    origin: str = ""
    destination: str = ""
    departure_date: str = ""
    return_date: str | None = None
    cabin_class: str = "economy"
    passengers: int = 1
    flexible_dates: bool = False

    # Raw fare data from Amadeus
    primary_fares: dict | None = None
    nearby_airport_fares: list[dict] = field(default_factory=list)
    geo_pricing_fares: list[dict] = field(default_factory=list)

    # Module results (populated progressively)
    module_results: dict[int, dict] = field(default_factory=dict)

    # Metadata
    baseline_price: float | None = None
    best_price_found: float | None = None

    def get_prior_results_summary(self, up_to_module: int) -> str:
        """Format prior module results as context for the next module."""
        if not self.module_results:
            return "No prior module results available."

        parts = []
        for mod_num in sorted(self.module_results.keys()):
            if mod_num >= up_to_module:
                break
            result = self.module_results[mod_num]
            parts.append(f"Module {mod_num} ({result.get('module_name', 'unknown')}): "
                         f"{_truncate(str(result.get('content', '')), 2000)}")
        return "\n\n".join(parts) if parts else "No prior module results available."

    def format_fare_data(self) -> str:
        """Format fare data for injection into prompts."""
        parts = []
        if self.primary_fares:
            parts.append(f"Primary route fares:\n{_truncate(str(self.primary_fares), 3000)}")
        if self.nearby_airport_fares:
            parts.append(f"Nearby airport fares:\n{_truncate(str(self.nearby_airport_fares), 2000)}")
        if self.geo_pricing_fares:
            parts.append(f"Geo-pricing fares:\n{_truncate(str(self.geo_pricing_fares), 2000)}")
        return "\n\n".join(parts) if parts else "No fare data available."


def _truncate(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text
    return text[:max_len] + "... [truncated]"


@dataclass
class ModuleResult:
    """Result from a single analysis module."""

    module_number: int
    module_name: str
    content: dict | list | str
    input_tokens: int = 0
    output_tokens: int = 0
    execution_time_ms: int = 0
    status: str = "complete"
    error: str | None = None


class BaseAnalysisModule(ABC):
    """Abstract base for all 7 analysis modules."""

    module_number: int = 0
    module_name: str = ""

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this module."""
        ...

    @abstractmethod
    def build_user_prompt(self, context: AnalysisContext) -> str:
        """Build the user prompt using accumulated context."""
        ...

    async def analyze(self, context: AnalysisContext) -> ModuleResult:
        """Execute this module's analysis using the Claude API.

        This method handles the full cycle: prompt construction,
        API call, and result packaging. Individual modules only
        need to implement get_system_prompt() and build_user_prompt().
        """
        from faregenie.app.services.claude_client import claude_client

        system_prompt = self.get_system_prompt()
        user_prompt = self.build_user_prompt(context)

        try:
            response = await claude_client.analyze(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
            )

            result = ModuleResult(
                module_number=self.module_number,
                module_name=self.module_name,
                content=response["content"],
                input_tokens=response["input_tokens"],
                output_tokens=response["output_tokens"],
                execution_time_ms=response["execution_time_ms"],
                status="complete",
            )

            # Store in context for subsequent modules
            context.module_results[self.module_number] = {
                "module_name": self.module_name,
                "content": response["content"],
            }

            return result

        except Exception as e:
            return ModuleResult(
                module_number=self.module_number,
                module_name=self.module_name,
                content={},
                status="failed",
                error=str(e),
            )
