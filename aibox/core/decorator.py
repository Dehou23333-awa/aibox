import inspect
import re
from typing import Callable, Optional, Dict, Any
from .models import Tool, Parameter
from .registry import registry

TYPE_MAP = {
    int: "integer",
    float: "number",
    str: "string",
    bool: "boolean",
    list: "array",
    dict: "object",
}

def _parse_param_descriptions(docstring: str) -> Dict[str, str]:
    if not docstring:
        return {}
    params = {}
    google_pattern = re.compile(r'^\s*([\w_]+)\s*(?:\([^)]+\))?:\s*(.*)', re.MULTILINE)
    sphinx_pattern = re.compile(r'^\s*:param\s+(?:[\w_]+\s+)?([\w_]+):\s*(.*)', re.MULTILINE)
    
    for match in google_pattern.finditer(docstring):
        name = match.group(1)
        if name not in ('Args', 'Arguments', 'Returns', 'Raises', 'Yields', 'Example', 'Examples'):
            params[name] = match.group(2).strip()
            
    for match in sphinx_pattern.finditer(docstring):
        params[match.group(1)] = match.group(2).strip()
        
    return params

def export_skill(
    name: Optional[str] = None,
    description: Optional[str] = None,
    requires_approval: bool = False,
):
    """
    Decorator to mark a function as an exportable Skill.
    """
    def decorator(func: Callable):
        tool_name = name or func.__name__
        # Use first line of docstring as description if not provided
        tool_desc = description
        if not tool_desc:
            doc = func.__doc__
            if doc:
                tool_desc = doc.strip().split("\n")[0].strip()
            else:
                tool_desc = ""
        
        sig = inspect.signature(func)
        param_descriptions = _parse_param_descriptions(func.__doc__ or "")
        
        parameters = []
        for param_name, param in sig.parameters.items():
            param_type = TYPE_MAP.get(param.annotation, "string")
            is_required = param.default == inspect.Parameter.empty
            default_val = None if is_required else param.default
            
            parameters.append(
                Parameter(
                    name=param_name,
                    type=param_type,
                    description=param_descriptions.get(param_name, ""),
                    required=is_required,
                    default=default_val,
                )
            )
        
        tool = Tool(
            name=tool_name,
            description=tool_desc,
            parameters=parameters,
            func=func,
            requires_approval=requires_approval,
        )
        registry.register(tool)
        
        return func
    return decorator
