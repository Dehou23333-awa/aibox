import os
import ast
import re
from typing import List, Dict, Any

class SkillScanner:
    def __init__(self, project_root: str):
        self.project_root = project_root

    def _parse_param_descriptions(self, docstring: str) -> Dict[str, str]:
        if not docstring:
            return {}
        params = {}
        # Google style: param_name (type): description or param_name: description
        google_pattern = re.compile(r'^\s*([\w_]+)\s*(?:\([^)]+\))?:\s*(.*)', re.MULTILINE)
        # Sphinx style: :param param_name: description or :param type param_name: description
        sphinx_pattern = re.compile(r'^\s*:param\s+(?:[\w_]+\s+)?([\w_]+):\s*(.*)', re.MULTILINE)
        
        for match in google_pattern.finditer(docstring):
            name = match.group(1)
            if name not in ('Args', 'Arguments', 'Returns', 'Raises', 'Yields', 'Example', 'Examples'):
                params[name] = match.group(2).strip()
                
        for match in sphinx_pattern.finditer(docstring):
            params[match.group(1)] = match.group(2).strip()
            
        return params

    def scan(self) -> List[Dict[str, Any]]:
        results = []
        for root, _, files in os.walk(self.project_root):
            # Skip common unnecessary directories
            if '__pycache__' in root or '.git' in root or 'venv' in root or '.env' in root:
                continue
                
            for file in files:
                if not file.endswith('.py') or file.startswith('test_'):
                    continue
                    
                file_path = os.path.join(root, file)
                module_path = self._get_module_path(file_path)
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        tree = ast.parse(f.read(), filename=file_path)
                    
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            for decorator in node.decorator_list:
                                if self._is_export_skill_decorator(decorator):
                                    tool_info = self._extract_tool_info(node, module_path)
                                    if tool_info:
                                        results.append(tool_info)
                except Exception as e:
                    # Skip files that can't be parsed
                    pass
        return results
        
    def _get_module_path(self, file_path: str) -> str:
        rel_path = os.path.relpath(file_path, self.project_root)
        if rel_path.endswith('.py'):
            rel_path = rel_path[:-3]
        return rel_path.replace(os.sep, '.')

    def _is_export_skill_decorator(self, node: ast.AST) -> bool:
        if isinstance(node, ast.Name) and node.id == 'export_skill':
            return True
        if isinstance(node, ast.Attribute) and node.attr == 'export_skill':
            return True
        if isinstance(node, ast.Call):
            return self._is_export_skill_decorator(node.func)
        return False
        
    def _extract_tool_info(self, node: ast.FunctionDef, module_path: str) -> Dict[str, Any]:
        # Basic extraction
        tool_name = node.name
        description = ast.get_docstring(node) or ""
        requires_approval = False
        
        # Check if decorator has arguments
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Call):
                for kw in decorator.keywords:
                    if kw.arg == 'name' and isinstance(kw.value, ast.Constant):
                        tool_name = kw.value.value
                    elif kw.arg == 'description' and isinstance(kw.value, ast.Constant):
                        description = kw.value.value
                    elif kw.arg == 'requires_approval' and isinstance(kw.value, ast.Constant):
                        requires_approval = kw.value.value
                        
        param_descriptions = self._parse_param_descriptions(ast.get_docstring(node) or "")
                        
        parameters = []
        for i, arg in enumerate(node.args.args):
            arg_name = arg.arg
            arg_type = 'string'  # default
            if arg.annotation:
                if isinstance(arg.annotation, ast.Name):
                    type_name = arg.annotation.id
                    if type_name == 'int': arg_type = 'integer'
                    elif type_name == 'float': arg_type = 'number'
                    elif type_name == 'bool': arg_type = 'boolean'
                    elif type_name == 'list': arg_type = 'array'
                    elif type_name == 'dict': arg_type = 'object'
            
            # Simple required check
            default_index = len(node.args.args) - len(node.args.defaults)
            is_required = i < default_index
                
            parameters.append({
                "name": arg_name,
                "type": arg_type,
                "description": param_descriptions.get(arg_name, ""),
                "required": is_required
            })
            
        return {
            "name": tool_name,
            "description": description.split('\n')[0] if description else "",
            "parameters": parameters,
            "requires_approval": requires_approval,
            "module": module_path,
            "func_name": node.name
        }
