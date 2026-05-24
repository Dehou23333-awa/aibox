import os
import click
from ..utils.ast_scanner import SkillScanner
from ..utils.skill_generator import SkillGenerator

@click.command()
@click.argument('path', default='.', type=click.Path(exists=True))
@click.option('--output', '-o', required=True, help='Output directory for the generated skill.')
def export_skill(path, output):
    """Generate Skill folder from project."""
    scanner = SkillScanner(os.path.abspath(path))
    tools = scanner.scan()
    
    if not tools:
        click.echo("No @export_skill functions found.")
        return
        
    generator = SkillGenerator(os.path.abspath(path), output)
    generator.generate(tools)
    
    click.echo(f"Successfully generated Skill in {output}")
    click.echo(f"Found tools: {', '.join([t['name'] for t in tools])}")
