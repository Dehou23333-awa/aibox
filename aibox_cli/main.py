import click
from .commands.scan import scan
from .commands.export_skill import export_skill
from .commands.test import test_cmd
from .commands.run import run_cmd

@click.group()
def cli():
    """AIBOX - AI Skill Adapter for Python"""
    pass

cli.add_command(scan, name="scan")
cli.add_command(export_skill, name="export-skill")
cli.add_command(test_cmd, name="test")
cli.add_command(run_cmd, name="run")

if __name__ == '__main__':
    cli()
