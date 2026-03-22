"""CLI commands for deck management."""

from __future__ import annotations

import click

from .client import AnkiClient, AnkiConnectError
from .helpers import success, error, info, header, print_table, dim


@click.group("deck")
def deck_group():
    """Manage Anki decks — list, create, delete, stats."""


@deck_group.command("list")
@click.pass_context
def deck_list(ctx: click.Context):
    """List all decks."""
    client: AnkiClient = ctx.obj["client"]
    try:
        mapping = client.deck_names_and_ids()
    except AnkiConnectError as e:
        error(str(e))

    if not mapping:
        info("No decks found.")
        return

    header("Your Decks")
    rows = [[name, str(did)] for name, did in sorted(mapping.items())]
    print_table(rows, headers=["Name", "ID"])
    click.echo()


@deck_group.command("create")
@click.argument("name")
@click.pass_context
def deck_create(ctx: click.Context, name: str):
    """Create a new deck. Use '::' for nested decks (e.g. 'Python::Basics')."""
    client: AnkiClient = ctx.obj["client"]
    try:
        deck_id = client.create_deck(name)
        success(f"Deck '{name}' created (id: {deck_id})")
    except AnkiConnectError as e:
        error(str(e))


@deck_group.command("delete")
@click.argument("name")
@click.option("--yes", "-y", is_flag=True, help="Skip confirmation.")
@click.pass_context
def deck_delete(ctx: click.Context, name: str, yes: bool):
    """Delete a deck and all its cards."""
    if not yes:
        click.confirm(f"  Delete deck '{name}' and ALL its cards?", abort=True)
    client: AnkiClient = ctx.obj["client"]
    try:
        client.delete_deck(name)
        success(f"Deck '{name}' deleted.")
    except AnkiConnectError as e:
        error(str(e))


@deck_group.command("stats")
@click.argument("name", required=False)
@click.pass_context
def deck_stats(ctx: click.Context, name: str | None):
    """Show study stats for a deck (or all decks)."""
    client: AnkiClient = ctx.obj["client"]
    try:
        if name:
            names = [name]
        else:
            names = sorted(client.deck_names())

        stats = client.get_deck_stats(names)
    except AnkiConnectError as e:
        error(str(e))

    header("Deck Stats")
    rows = []
    for deck_id, s in stats.items():
        rows.append([
            s.get("name", "?"),
            str(s.get("new_count", 0)),
            str(s.get("learn_count", 0)),
            str(s.get("review_count", 0)),
            str(s.get("total_in_deck", 0)),
        ])
    print_table(rows, headers=["Deck", "New", "Learn", "Review", "Total"])
    click.echo()
