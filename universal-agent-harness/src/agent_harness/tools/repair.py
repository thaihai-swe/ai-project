"""Deterministic multi-strategy JSON repair engine."""

import json
import re
from typing import Any


class JSONRepairEngine:
    """Multi-strategy deterministic JSON healing engine for LLM outputs."""

    @classmethod
    def repair(cls, raw: str | dict[str, Any]) -> dict[str, Any]:
        """Heals malformed JSON through sequential deterministic repair stages.

        Returns a parsed dictionary, or raises json.JSONDecodeError if unrecoverable.
        """
        if isinstance(raw, dict):
            return raw

        if not isinstance(raw, str):
            raise TypeError(f"Expected str or dict, got {type(raw).__name__}")

        cleaned = raw.strip()
        if not cleaned:
            return {}

        # Fast path
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

        # Stage 1: Strip markdown code blocks
        if cleaned.startswith("```"):
            lines = cleaned.splitlines()
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            cleaned = "\n".join(lines).strip()
            try:
                parsed = json.loads(cleaned)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                pass

        # Stage 2: Remove trailing commas in objects and arrays
        cleaned = re.sub(r",\s*([\]}])", r"\1", cleaned)
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

        # Stage 3: Auto-quote unquoted object keys (e.g. {key: "val"} -> {"key": "val"})
        cleaned = re.sub(
            r'([{,]\s*)([a-zA-Z_][a-zA-Z0-9_-]*)\s*:',
            r'\1"\2":',
            cleaned,
        )
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

        # Stage 4: Normalize Python single-quoted dicts ({'a': 1} -> {"a": 1})
        if "'" in cleaned and '"' not in cleaned:
            candidate = cleaned.replace("'", '"')
            try:
                parsed = json.loads(candidate)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                pass

        # Stage 5: Auto-close truncated brackets/braces
        stack: list[str] = []
        in_string = False
        escape = False

        for char in cleaned:
            if escape:
                escape = False
                continue
            if char == "\\":
                escape = True
                continue
            if char == '"':
                in_string = not in_string
                continue
            if in_string:
                continue
            if char in "{[":
                stack.append("}" if char == "{" else "]")
            elif char in "}]" and stack and stack[-1] == char:
                stack.pop()

        repaired_truncated = cleaned
        if in_string:
            repaired_truncated += '"'

        # Strip dangling trailing comma
        repaired_truncated = re.sub(r",\s*$", "", repaired_truncated)

        while stack:
            repaired_truncated += stack.pop()

        try:
            parsed = json.loads(repaired_truncated)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

        # If all deterministic stages fail, perform one final standard parse to raise JSONDecodeError
        final_parse = json.loads(cleaned)
        if isinstance(final_parse, dict):
            return final_parse
        return {"data": final_parse}
