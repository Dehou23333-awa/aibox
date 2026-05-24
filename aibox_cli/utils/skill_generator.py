import os
import json
from typing import List, Dict, Any

class SkillGenerator:
    def __init__(self, project_root: str, output_dir: str):
        self.project_root = os.path.abspath(project_root)
        self.output_dir = os.path.abspath(output_dir)

    def generate(self, tools: List[Dict[str, Any]]):
        os.makedirs(os.path.join(self.output_dir, "scripts"), exist_ok=True)
        
        self._generate_executor()
        self._generate_tool_scripts(tools)
        self._generate_skill_md(tools)

    def _generate_executor(self):
        executor_path = os.path.join(self.output_dir, "scripts", "executor.py")
        content = """import sys
import json
import os

def run_tool(tool_name: str, params_json: str, project_root: str = None) -> str:
    if project_root and project_root not in sys.path:
        sys.path.insert(0, project_root)
        
    try:
        from aibox.cli_executor import run_tool as aibox_run_tool
        return aibox_run_tool(tool_name, params_json, project_root)
    except Exception as e:
        error_info = {
            "error": type(e).__name__,
            "message": str(e)
        }
        return json.dumps(error_info, ensure_ascii=False)
"""
        with open(executor_path, "w", encoding="utf-8") as f:
            f.write(content)

    def _generate_tool_scripts(self, tools: List[Dict[str, Any]]):
        for tool in tools:
            script_path = os.path.join(self.output_dir, "scripts", f"{tool['name']}.py")
            module_import = f"import {tool['module']}"
            
            content = f"""#!/usr/bin/env python3
import sys
import json
import os

# Set stdout to utf-8 to avoid UnicodeEncodeError on Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Insert project root to sys.path
PROJECT_ROOT = {repr(self.project_root)}
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Import the module to register the tool
{module_import}

from executor import run_tool

if __name__ == "__main__":
    params_json = sys.argv[1] if len(sys.argv) > 1 else "{{}}"
    result = run_tool("{tool['name']}", params_json, project_root=PROJECT_ROOT)
    print(result)
"""
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(content)
                
            if os.name == 'posix':
                os.chmod(script_path, 0o755)

    def _generate_skill_md(self, tools: List[Dict[str, Any]]):
        md_path = os.path.join(self.output_dir, "SKILL.md")
        project_name = os.path.basename(self.project_root)
        
        tool_summaries = ", ".join([t['name'] for t in tools])
        
        lines = [
            "---",
            f'name: "{project_name} Skills"',
            f'description: "提供以下能力：{tool_summaries}"',
            "---",
            "",
            "# 使用说明",
            "",
            "你可以通过运行以下 Python 脚本来调用本 Skills 提供的功能。",
            "",
            "## 可用工具",
            ""
        ]
        
        for i, tool in enumerate(tools, 1):
            approval_note = " **(⚠️ 此操作需要用户批准)**" if tool.get('requires_approval') else ""
            lines.append(f"{i}. **{tool['name']}**{approval_note} - {tool['description']}")
            for p in tool['parameters']:
                req_str = "required" if p['required'] else "optional"
                desc_str = f" - {p['description']}" if p.get('description') else ""
                lines.append(f"   - `{p['name']}` ({p['type']}, {req_str}){desc_str}")
            lines.append("   运行方式：")
            lines.append("   ```bash")
            dummy_params = {p['name']: p['type'] for p in tool['parameters']}
            params_str = json.dumps(dummy_params)
            lines.append(f"   python scripts/{tool['name']}.py '{params_str}'")
            lines.append("   ```")
            lines.append("")
            
        with open(md_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
