"""Bounded tools for the voice assistant."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Intent, ToolResult


class VoiceToolRegistry:
    """Execute only approved assistant tools."""

    def execute(self, intent: Intent) -> ToolResult:
        """Sequence 05: call the tool selected by the intent router."""

        # The weather and reminder tools are deterministic stand-ins for real
        # integrations. Keeping them behind a registry teaches the boundary
        # where auth, rate limits, and side-effect controls would live.
        if intent.name == "get_weather":
            city = intent.slots.get("city", "current location")
            return ToolResult("weather.lookup", f"The weather in {city} is clear.", True)
        if intent.name == "create_reminder":
            task = intent.slots.get("task", "follow up")
            return ToolResult("reminder.create", f"Reminder created: {task}.", True)
        return ToolResult("none", "I need a little more detail before I can help.", False)
