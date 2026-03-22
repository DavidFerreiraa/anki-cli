"""CLI commands for tag management."""

from __future__ import annotations

import click

from .client import AnkiClient, AnkiConnectError
from .helpers import success, error, info, header


@click.group("tag")
def tag_group():
    """Manage tags on notes."""


@tag_group.command("list")
@click.pass_context
def tag_list(ctx: click.Context):
    """List all tags in your collection."""
    client: AnkiClient = ctx.obj["client"]
    try:
        tags = sorted(client.get_tags())
    except AnkiConnectError as e:
        error(str(e))

    if not tags:
        info("No tags found.")
        return

    header(f"Tags ({len(tags)})")
    for t in tags:
        click.echo(f"  • {t}")
    click.echo()


@tag_group.command("add")
@click.argument("tags")
@click.argument("query")
@click.pass_context
def tag_add(ctx: click.Context, tags: str, query: str):
    """Add tags to notes matching a query.

    Example: anki tag add "verb grammar" "deck:German"
    """
    client: AnkiClient = ctx.obj["client"]
    try:
        note_ids = client.find_notes(query)
        if not note_ids:
            info(f"No notes match '{query}'.")
            return
        client.add_tags(note_ids, tags)
        success(f"Added tag(s) '{tags}' to {len(note_ids)} note(s).")
    except AnkiConnectError as e:
        error(str(e))


@tag_group.command("remove")
@click.argument("tags")
@click.argument("query")
@click.pass_context
def tag_remove(ctx: click.Context, tags: str, query: str):
    """Remove tags from notes matching a query.

    Example: anki tag remove "old-tag" "deck:German"
    """
    client: AnkiClient = ctx.obj["client"]
    try:
        note_ids = client.find_notes(query)
        if not note_ids:
            info(f"No notes match '{query}'.")
            return
        client.remove_tags(note_ids, tags)
        success(f"Removed tag(s) '{tags}' from {len(note_ids)} note(s).")
    except AnkiConnectError as e:
        error(str(e))


@tag_group.command("clean")
@click.pass_context
def tag_clean(ctx: click.Context):
    """Remove unused tags from the collection."""
    client: AnkiClient = ctx.obj["client"]
    try:
        client.clear_unused_tags()
        success("Unused tags cleared.")
    except AnkiConnectError as e:
        error(str(e))
