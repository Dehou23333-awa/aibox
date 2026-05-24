from typing import Any, Callable, List, Optional
from pydantic import BaseModel, Field

class Parameter(BaseModel):
    name: str
    type: str  # Mapped JSON Schema type (e.g., "string", "integer")
    description: str = ""
    required: bool = True
    default: Any = None

class Tool(BaseModel):
    name: str
    description: str = ""
    parameters: List[Parameter] = Field(default_factory=list)
    func: Callable
    requires_approval: bool = False
