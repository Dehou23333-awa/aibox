from typing import Dict, List
from .models import Tool

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool):
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' not found in registry.")
        return self._tools[name]

    def list(self) -> List[Tool]:
        return list(self._tools.values())

    def clear(self):
        self._tools.clear()

# Global registry instance
registry = ToolRegistry()
