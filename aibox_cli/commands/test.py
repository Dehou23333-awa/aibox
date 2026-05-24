import sys
import os
import json
import click
import importlib

@click.command()
@click.argument('tool_name')
@click.option('--params', default='{}', help='JSON string of parameters')
@click.option('--project-root', default='.', help='Project root directory')
def test_cmd(tool_name, params, project_root):
    """Test calling a tool dynamically."""
    from aibox.cli_executor import run_tool
    from ..utils.ast_scanner import SkillScanner
    
    project_root = os.path.abspath(project_root)
    scanner = SkillScanner(project_root)
    tools = scanner.scan()
    
    tool_info = next((t for t in tools if t['name'] == tool_name), None)
    if not tool_info:
        click.echo(f"Tool {tool_name} not found.")
        return
        
    sys.path.insert(0, project_root)
    importlib.import_module(tool_info['module'])
    
    click.echo(f"Testing tool: {tool_name}")
    click.echo(f"Parameters: {params}")
    
    result = run_tool(tool_name, params, project_root)
    click.echo("Result:")
    click.echo(result)
