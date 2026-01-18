from typing import Literal

import click

from flashcard_converter.core.service import convert_deck
from flashcard_converter.utils.config import config
from flashcard_converter.utils.notion import set_notion_token


@click.command()
@click.argument("paths", nargs=-1, required=True)
@click.option(
    "--strategy",
    type=click.Choice(["merge", "rebase"]),
    default="merge",
    help="Strategy to use (merge or rebase)",
)
@click.option("--notion-token", default=None, help="Optional Notion token")
@click.option("--delimiter", default=":", help="Delimiter to use between question and answer")
def cli(
    paths: tuple[str, ...],
    strategy: Literal["merge", "rebase"],
    notion_token: str | None,
    delimiter: str,
) -> None:
    """
    A CLI tool that takes one or more input paths/page ids and one output path.
    The last positional argument is considered the output path.
    """
    if len(paths) < 2:
        click.echo("Error: At least one input and one output are required.")
        raise click.UsageError("Insufficient arguments provided.")

    *inputs, output = paths

    if notion_token:
        config.set_config("NOTION_TOKEN", notion_token)
        set_notion_token(notion_token)

    try:
        # For now, only handle single file conversion
        if len(inputs) == 1:
            convert_deck(inputs[0], output)
        else:
            click.echo("Multi-file conversion not yet implemented.")
            click.echo(f"Inputs: {inputs}")
            click.echo(f"Output: {output}")
            click.echo(f"Strategy: {strategy}")
            click.echo(f"Delimiter: {delimiter}")
    except (ValueError, FileNotFoundError, IOError, NotImplementedError, RuntimeError) as e:
        raise click.ClickException(str(e))
