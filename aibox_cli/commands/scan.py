import os
import json
import click
from ..utils.ast_scanner import SkillScanner

@click.command()
@click.argument('path', default='.', type=click.Path(exists=True))
def scan(path):
    """Scan directory for @export_skill functions."""
    scanner = SkillScanner(os.path.abspath(path))
    results = scanner.scan()
    
    click.echo(json.dumps(results, indent=2, ensure_ascii=False))
