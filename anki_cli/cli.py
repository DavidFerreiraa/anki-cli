"""Main CLI entry point — assembles all command groups."""

from __future__ import annotations

import click

from . import __version__
from .client import AnkiClient, AnkiConnectError
from .helpers import error, success, info, header

from .cmd_deck import deck_group
from .cmd_card import card_group
from .cmd_browse import browse_group
from .cmd_stats import stats_group
from .cmd_tags import tag_group
from .cmd_io import io_group


@click.group()
@click.version_option(__version__, prog_name="anki-cli")
@click.option(
    "--url",
    default="http://localhost:8765",
    envvar="ANKI_CONNECT_URL",
    help="AnkiConnect URL (default: http://localhost:8765).",
)
@click.pass_context
def cli(ctx: click.Context, url: str):
    """anki-cli — manage your Anki collection from the terminal.

    Requires Anki running with the AnkiConnect add-on installed.
    Install it from: https://ankiweb.net/shared/info/2055492159
    """
    ctx.ensure_object(dict)
    ctx.obj["client"] = AnkiClient(url=url)


# Register all command groups
cli.add_command(deck_group)
cli.add_command(card_group)
cli.add_command(browse_group)
cli.add_command(stats_group)
cli.add_command(tag_group)
cli.add_command(io_group)


# ------------------------------------------------------------------ #
#  Top-level convenience commands                                      #
# ------------------------------------------------------------------ #

@cli.command("ping")
@click.pass_context
def ping(ctx: click.Context):
    """Check if AnkiConnect is reachable."""
    client: AnkiClient = ctx.obj["client"]
    if client.ping():
        ver = client.version()
        success(f"AnkiConnect is running (version {ver})")
    else:
        error("Cannot reach AnkiConnect. Is Anki running?")


@cli.command("sync")
@click.pass_context
def sync(ctx: click.Context):
    """Trigger an AnkiWeb sync."""
    client: AnkiClient = ctx.obj["client"]
    try:
        client.sync()
        success("Sync triggered.")
    except AnkiConnectError as e:
        error(str(e))


@cli.command("models")
@click.pass_context
def models(ctx: click.Context):
    """List available note types (models) and their fields."""
    client: AnkiClient = ctx.obj["client"]
    try:
        model_list = sorted(client.model_names())
    except AnkiConnectError as e:
        error(str(e))

    for m in model_list:
        try:
            fields = client.model_field_names(m)
            header(m)
            for f in fields:
                info(f"  • {f}")
        except AnkiConnectError:
            header(f"{m} (could not fetch fields)")
    click.echo()


@cli.command("quick")
@click.argument("front")
@click.argument("back")
@click.option("--deck", "-d", "deck_name", required=True, help="Target deck.")
@click.option("--tags", "-t", default="", help="Space-separated tags.")
@click.pass_context
def quick_add(ctx: click.Context, front: str, back: str, deck_name: str, tags: str):
    """Quickly add a Basic card: anki quick "front" "back" -d MyDeck"""
    client: AnkiClient = ctx.obj["client"]
    tag_list = [t.strip() for t in tags.split() if t.strip()]
    try:
        note_id = client.add_note(
            deck=deck_name,
            model="Basic",
            fields={"Front": front, "Back": back},
            tags=tag_list,
        )
        success(f"Card added (note id: {note_id})")
    except AnkiConnectError as e:
        error(str(e))


def main():
    cli()


if __name__ == "__main__":
    main()
