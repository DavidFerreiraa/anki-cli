"""CLI commands for browsing and searching cards."""

from __future__ import annotations

import click

from .client import AnkiClient, AnkiConnectError
from .helpers import error, header, info, print_table, truncate, dim, pick_deck


@click.group("browse")
def browse_group():
    """Browse and search cards in your collection."""


@browse_group.command("search")
@click.argument("query")
@click.option("--limit", "-l", default=20, help="Max results to show.")
@click.option("--show-tags", is_flag=True, help="Include tags column.")
@click.pass_context
def browse_search(ctx: click.Context, query: str, limit: int, show_tags: bool):
    """Search cards using Anki query syntax.

    Examples:
      anki browse search "deck:Python"
      anki browse search "tag:verb front:*essen*"
      anki browse search "is:due"
    """
    client: AnkiClient = ctx.obj["client"]
    try:
        note_ids = client.find_notes(query)
    except AnkiConnectError as e:
        error(str(e))

    if not note_ids:
        info(f"No notes match '{query}'.")
        return

    total = len(note_ids)
    note_ids = note_ids[:limit]

    try:
        notes = client.notes_info(note_ids)
    except AnkiConnectError as e:
        error(str(e))

    header(f"Results for '{query}' ({total} total, showing {len(notes)})")

    headers_list = ["ID", "Model", "Fields"]
    if show_tags:
        headers_list.append("Tags")

    rows = []
    for n in notes:
        fields_preview = " | ".join(
            truncate(v.get("value", ""), 30)
            for v in list(n.get("fields", {}).values())[:3]
        )
        row = [str(n["noteId"]), n.get("modelName", "?"), fields_preview]
        if show_tags:
            row.append(", ".join(n.get("tags", [])))
        rows.append(row)

    print_table(rows, headers=headers_list)
    if total > limit:
        click.echo(dim(f"\n  … and {total - limit} more. Use --limit to see more."))
    click.echo()


@browse_group.command("show")
@click.argument("note_id", type=int)
@click.pass_context
def browse_show(ctx: click.Context, note_id: int):
    """Show full details of a specific note."""
    client: AnkiClient = ctx.obj["client"]
    try:
        notes = client.notes_info([note_id])
    except AnkiConnectError as e:
        error(str(e))

    if not notes:
        error(f"Note {note_id} not found.")

    n = notes[0]
    header(f"Note #{n['noteId']}")
    info(f"Model: {n.get('modelName', '?')}")
    info(f"Tags:  {', '.join(n.get('tags', [])) or '(none)'}")
    click.echo()

    for fname, fdata in n.get("fields", {}).items():
        click.secho(f"  [{fname}]", fg="cyan")
        click.echo(f"  {fdata.get('value', '')}")
        click.echo()


@browse_group.command("deck")
@click.argument("deck_name", required=False)
@click.option("--limit", "-l", default=20, help="Max results.")
@click.pass_context
def browse_deck(ctx: click.Context, deck_name: str | None, limit: int):
    """List cards in a specific deck."""
    client: AnkiClient = ctx.obj["client"]

    if not deck_name:
        deck_name = pick_deck(client, prompt="Browse deck")

    try:
        note_ids = client.find_notes(f'"deck:{deck_name}"')
    except AnkiConnectError as e:
        error(str(e))

    if not note_ids:
        info(f"No notes in '{deck_name}'.")
        return

    total = len(note_ids)
    note_ids = note_ids[:limit]

    try:
        notes = client.notes_info(note_ids)
    except AnkiConnectError as e:
        error(str(e))

    header(f"Cards in '{deck_name}' ({total} total)")
    rows = []
    for n in notes:
        fields_preview = " | ".join(
            truncate(v.get("value", ""), 40)
            for v in list(n.get("fields", {}).values())[:2]
        )
        rows.append([str(n["noteId"]), fields_preview])
    print_table(rows, headers=["ID", "Content"])
    click.echo()


@browse_group.command("open")
@click.argument("query", default="")
@click.pass_context
def browse_open(ctx: click.Context, query: str):
    """Open the Anki browser GUI with an optional search query."""
    client: AnkiClient = ctx.obj["client"]
    try:
        client.gui_browse(query)
        info(f"Opened Anki browser{' with query: ' + query if query else ''}.")
    except AnkiConnectError as e:
        error(str(e))
