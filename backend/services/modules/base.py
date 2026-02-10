import json
import re
from abc import ABC, abstractmethod
from typing import Any

import anthropic

from config import get_settings

settings = get_settings()


class BaseModule(ABC):
    """Base class for all AI analysis modules."""

    MODULE_NAME: str = ""

    def __init__(self, resume_text: str, job_posting: dict, context: dict):
        self.resume_text = resume_text
        self.job_posting = job_posting
        self.context = context  # Accumulated results from prior modules

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this module."""
        ...

    def build_user_message(self) -> str:
        """Build the user message with resume, job posting, and context."""
        parts = []

        parts.append("=== RESUME ===")
        parts.append(self.resume_text)
        parts.append("")

        parts.append("=== JOB POSTING ===")
        if self.job_posting.get("title"):
            parts.append(f"Title: {self.job_posting['title']}")
        if self.job_posting.get("company"):
            parts.append(f"Company: {self.job_posting['company']}")
        if self.job_posting.get("location"):
            parts.append(f"Location: {self.job_posting['location']}")
        parts.append(f"Description:\n{self.job_posting.get('description', self.job_posting.get('raw_text', ''))}")
        parts.append("")

        if self.context:
            parts.append("=== PREVIOUS MODULE RESULTS ===")
            for module_name, module_summary in self.context.items():
                parts.append(f"--- {module_name.upper()} ---")
                parts.append(str(module_summary))
                parts.append("")

        parts.append("Please analyze and provide your output as structured JSON wrapped in <analysis_output> tags.")

        return "\n".join(parts)

    async def execute(self, client: anthropic.AsyncAnthropic) -> dict:
        """Execute the module and return parsed output."""
        message = await client.messages.create(
            model=settings.CLAUDE_MODEL,
            max_tokens=settings.CLAUDE_MAX_TOKENS,
            system=self.get_system_prompt(),
            messages=[{"role": "user", "content": self.build_user_message()}],
        )

        raw_text = message.content[0].text
        return self._parse_output(raw_text)

    def _parse_output(self, raw_text: str) -> dict:
        """Extract JSON from <analysis_output> tags."""
        pattern = r"<analysis_output>(.*?)</analysis_output>"
        match = re.search(pattern, raw_text, re.DOTALL)
        if match:
            json_str = match.group(1).strip()
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                # Try to fix common JSON issues
                json_str = self._fix_json(json_str)
                return json.loads(json_str)

        # Fallback: try to find any JSON block
        json_match = re.search(r"\{[\s\S]*\}", raw_text)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError:
                pass

        # Last resort: return raw text as summary
        return {
            "module": self.MODULE_NAME,
            "summary": raw_text[:2000],
            "raw_output": raw_text,
            "parse_error": True,
        }

    def _fix_json(self, json_str: str) -> str:
        """Attempt to fix common JSON formatting issues from LLM output."""
        # Remove trailing commas before closing brackets
        json_str = re.sub(r",\s*([}\]])", r"\1", json_str)
        # Remove markdown code fences if present
        json_str = re.sub(r"```json\s*", "", json_str)
        json_str = re.sub(r"```\s*$", "", json_str)
        return json_str
