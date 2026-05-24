import json
import sys
import traceback
from typing import Optional
from .core.registry import registry

def run_tool(tool_name: str, params_json: str, project_root: Optional[str] = None) -> str:
    """
    Called by generated scripts.
    Dynamically imports user project (if needed), finds the tool in the registry,
    parses params_json, calls the function, and returns the string result.
    """
    if project_root and project_root not in sys.path:
        sys.path.insert(0, project_root)

    try:
        tool = registry.get(tool_name)
        params = json.loads(params_json) if params_json else {}
        
        result = tool.func(**params)
        
        # Convert result to string or JSON
        if not isinstance(result, str):
            result = json.dumps(result, ensure_ascii=False)
            
        return result
    except Exception as e:
        error_info = {
            "error": type(e).__name__,
            "message": str(e),
            # Do not include traceback in standard output to AI unless debugging
            # "traceback": traceback.format_exc()
        }
        return json.dumps(error_info, ensure_ascii=False)
