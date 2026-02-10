"""Parse and validate structured JSON output from Claude analysis modules."""

import json
import logging
import re
from typing import Any, Optional

from pydantic import BaseModel, ValidationError

from app.services.claude_client import ClaudeClient

logger = logging.getLogger(__name__)


class ParseError(Exception):
    """Raised when output cannot be parsed."""
    pass


class AnalysisOutputParser:
    """Extract and validate structured JSON from Claude responses."""

    def __init__(self, claude_client: Optional[ClaudeClient] = None):
        self.claude = claude_client

    def parse(self, raw_response: str) -> dict[str, Any]:
        """Extract structured JSON from Claude's response."""
        match = re.search(
            r"<analysis_output>(.*?)</analysis_output>",
            raw_response,
            re.DOTALL,
        )
        if not match:
            raise ParseError("No <analysis_output> tags found in response")

        json_str = match.group(1).strip()

        # Handle potential markdown code fences
        json_str = re.sub(r"^```json\n?", "", json_str)
        json_str = re.sub(r"\n?```$", "", json_str)

        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ParseError(f"Invalid JSON in analysis output: {e}")

    async def parse_with_retry(self, raw_response: str) -> dict[str, Any]:
        """Parse output, retrying with Claude if JSON is malformed."""
        try:
            return self.parse(raw_response)
        except ParseError as e:
            if not self.claude:
                raise

            logger.warning(f"Initial parse failed ({e}), asking Claude to fix JSON")
            # Extract the raw content between tags for repair
            match = re.search(
                r"<analysis_output>(.*?)</analysis_output>",
                raw_response,
                re.DOTALL,
            )
            if not match:
                raise

            fixed_response = await self.claude.retry_parse(match.group(1), str(e))
            return self.parse(fixed_response)

    def validate(self, data: dict, model_class: type[BaseModel]) -> BaseModel:
        """Validate parsed data against a Pydantic model."""
        try:
            return model_class.model_validate(data)
        except ValidationError as e:
            logger.warning(f"Validation failed for {model_class.__name__}: {e}")
            raise
