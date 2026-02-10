"""Anthropic Claude API client for AI analysis."""

import json
import logging
import time

import anthropic

from faregenie.app.config import settings

logger = logging.getLogger(__name__)


class ClaudeClient:
    """Wrapper around the Anthropic Claude API for structured analysis."""

    def __init__(self) -> None:
        self.client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self.model = settings.claude_model

    async def analyze(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.3,
    ) -> dict:
        """Run a single analysis prompt and return structured results.

        Args:
            system_prompt: System-level instructions for the module.
            user_prompt: User-level prompt with fare data and context.
            max_tokens: Maximum output tokens.
            temperature: Sampling temperature (lower = more deterministic).

        Returns:
            Dictionary with 'content' (parsed JSON or raw text),
            'input_tokens', 'output_tokens', and 'execution_time_ms'.
        """
        start = time.monotonic()

        response = await self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )

        execution_time_ms = int((time.monotonic() - start) * 1000)

        raw_text = response.content[0].text
        input_tokens = response.usage.input_tokens
        output_tokens = response.usage.output_tokens

        # Attempt to parse JSON from the response
        content = self._extract_json(raw_text)

        return {
            "content": content,
            "raw_text": raw_text,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "execution_time_ms": execution_time_ms,
        }

    @staticmethod
    def _extract_json(text: str) -> dict | list | str:
        """Try to extract JSON from the response, falling back to raw text."""
        # Try direct parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try extracting from markdown code blocks
        for marker in ("```json", "```"):
            if marker in text:
                start = text.index(marker) + len(marker)
                end = text.index("```", start)
                try:
                    return json.loads(text[start:end].strip())
                except (json.JSONDecodeError, ValueError):
                    pass

        return text


claude_client = ClaudeClient()
