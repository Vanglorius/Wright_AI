"""Claude API client for running analysis modules."""

import logging
from typing import Any

import anthropic

from app.config import get_settings

logger = logging.getLogger(__name__)


class ClaudeClient:
    """Wrapper around the Anthropic API for CreatorPulse analysis."""

    def __init__(self):
        settings = get_settings()
        self.client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self.model = settings.claude_model

    async def analyze(
        self,
        system_prompt: str,
        user_message: str,
        max_tokens: int = 4096,
    ) -> str:
        """Send an analysis prompt to Claude and return the raw response text."""
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}],
            )
            return response.content[0].text
        except anthropic.APIError as e:
            logger.error(f"Claude API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error calling Claude: {e}")
            raise

    async def retry_parse(
        self,
        malformed_json: str,
        error_message: str,
    ) -> str:
        """Ask Claude to fix malformed JSON output."""
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system="You are a JSON repair assistant. Fix the malformed JSON and return ONLY the corrected JSON wrapped in <analysis_output> tags. Do not add any explanation.",
            messages=[
                {
                    "role": "user",
                    "content": f"The following JSON has a parsing error:\n\nError: {error_message}\n\nMalformed JSON:\n{malformed_json}\n\nPlease fix it and return the corrected JSON wrapped in <analysis_output> tags.",
                }
            ],
        )
        return response.content[0].text
