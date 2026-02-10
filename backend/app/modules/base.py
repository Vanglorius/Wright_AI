"""Base class for all analysis modules."""

import json
import logging
from abc import ABC, abstractmethod
from typing import Any, Optional

from pydantic import BaseModel

from app.services.claude_client import ClaudeClient
from app.services.output_parser import AnalysisOutputParser

logger = logging.getLogger(__name__)


class AnalysisModule(ABC):
    """Base class for analysis pipeline modules.

    Each module receives channel analytics data and accumulated context
    from previous modules, then produces structured analysis output.
    """

    name: str = ""
    max_tokens: int = 4096

    def __init__(self, channel_data: dict[str, Any], context: dict[str, Any]):
        self.channel_data = channel_data
        self.context = context
        self.parser = AnalysisOutputParser()

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this module."""
        ...

    @abstractmethod
    def get_output_model(self) -> Optional[type[BaseModel]]:
        """Return the Pydantic model for validating output, or None."""
        ...

    def build_user_message(self) -> str:
        """Build the user message with channel data and accumulated context."""
        parts = [
            "CHANNEL ANALYTICS DATA:",
            json.dumps(self.channel_data, indent=2, default=str),
        ]

        if self.context:
            parts.append("\nCONTEXT FROM PREVIOUS ANALYSIS:")
            for module_name, summary in self.context.items():
                parts.append(f"\n{module_name.replace('_', ' ').title()} findings: {summary}")

        parts.append(f"\nNow run the {self.name.replace('_', ' ').title()} analysis for this channel.")
        return "\n".join(parts)

    async def execute(self, claude: ClaudeClient, retries: int = 3) -> dict[str, Any]:
        """Execute the module analysis with retries."""
        system_prompt = self.get_system_prompt()
        user_message = self.build_user_message()
        parser = AnalysisOutputParser(claude)
        last_error = None

        for attempt in range(retries):
            try:
                raw_response = await claude.analyze(
                    system_prompt=system_prompt,
                    user_message=user_message,
                    max_tokens=self.max_tokens,
                )
                parsed = await parser.parse_with_retry(raw_response)

                # Validate against Pydantic model if one is defined
                model_class = self.get_output_model()
                if model_class:
                    parser.validate(parsed, model_class)

                return parsed

            except Exception as e:
                last_error = e
                logger.warning(
                    f"Module {self.name} attempt {attempt + 1}/{retries} failed: {e}"
                )
                if attempt < retries - 1:
                    import asyncio
                    await asyncio.sleep(2 ** attempt)

        logger.error(f"Module {self.name} failed after {retries} attempts: {last_error}")
        raise last_error
