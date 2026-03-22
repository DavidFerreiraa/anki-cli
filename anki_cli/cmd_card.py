"""CLI commands for card/note creation and management."""

from __future__ import annotations

import click

from .client import AnkiClient, AnkiConnectError
from .helpers import (
    success, error, info, header, warn,
    pick_deck, pick_model, truncate,
)


@click.group("card")
def card_group():
    """Add, view, and manage cards/notes."""


# ------------------------------------------------------------------ #
#  Quick-add (Basic front/back)                                        #
# ------------------------------------------------------------------ #

@card_group.command("add")
@click.option("--deck", "-d", "deck_name", default=None, help="Target deck name.")
@click.option("--front", "-f", default=None, help="Front side text.")
@click.option("--back", "-b", default=None, help="Back side text.")
@click.option("--model", "-m", "model_name", default="Basic", help="Note type (default: Basic).")
@click.option("--tags", "-t", default="", help="Space-separated tags.")
@click.option("--allow-duplicate", is_flag=True, help="Allow adding duplicate cards.")
@click.pass_context
def card_add(
    ctx: click.Context,
    deck_name: str | None,
    front: str | None,
    back: str | None,
    model_name: str,
    tags: str,
    allow_duplicate: bool,
):
    """Add a card. Prompts interactively if --front/--back are omitted."""
    client: AnkiClient = ctx.obj["client"]

    # Interactive deck picker if not provided
    if not deck_name:
        deck_name = pick_deck(client)

    # Get model fields so we know what to ask for
    try:
        fields = client.model_field_names(model_name)
    except AnkiConnectError as e:
        error(f"Model '{model_name}' not found: {e}")

    # For Basic model, use --front/--back shortcuts
    if model_name == "Basic" and len(fields) >= 2:
        if not front:
            front = click.prompt(f"  {fields[0]}")
        if not back:
            back = click.prompt(f"  {fields[1]}")
        field_values = {fields[0]: front, fields[1]: back}
    else:
        # Generic: prompt for each field
        field_values = {}
        for f in fields:
            field_values[f] = click.prompt(f"  {f}")

    tag_list = [t.strip() for t in tags.split() if t.strip()]

    try:
        note_id = client.add_note(
            deck=deck_name,
            model=model_name,
            fields=field_values,
            tags=tag_list,
            allow_duplicate=allow_duplicate,
        )
        success(f"Card added to '{deck_name}' (note id: {note_id})")
    except AnkiConnectError as e:
        error(str(e))


# ------------------------------------------------------------------ #
#  Batch add (interactive loop)                                        #
# ------------------------------------------------------------------ #

@card_group.command("batch")
@click.option("--deck", "-d", "deck_name", default=None, help="Target deck.")
@click.option("--model", "-m", "model_name", default="Basic", help="Note type.")
@click.option("--tags", "-t", default="", help="Tags applied to all cards.")
@click.pass_context
def card_batch(ctx: click.Context, deck_name: str | None, model_name: str, tags: str):
    """Add multiple cards in a loop. Enter empty front to stop."""
    client: AnkiClient = ctx.obj["client"]

    if not deck_name:
        deck_name = pick_deck(client)

    try:
        fields = client.model_field_names(model_name)
    except AnkiConnectError as e:
        error(f"Model '{model_name}' not found: {e}")

    tag_list = [t.strip() for t in tags.split() if t.strip()]
    count = 0

    header(f"Batch add to '{deck_name}' — leave {fields[0]} empty to finish")
    click.echo()

    while True:
        field_values = {}
        for i, f in enumerate(fields):
            val = click.prompt(f"  {f}", default="", show_default=False)
            if i == 0 and not val:
                break
            field_values[f] = val
        else:
            try:
                client.add_note(
                    deck=deck_name,
                    model=model_name,
                    fields=field_values,
                    tags=tag_list,
                )
                count += 1
                info(f"Card #{count} added.")
                click.echo()
                continue
            except AnkiConnectError as e:
                warn(f"Failed: {e}")
                click.echo()
                continue
        break

    success(f"{count} card(s) added to '{deck_name}'.")


# ------------------------------------------------------------------ #
#  Delete cards                                                        #
# ------------------------------------------------------------------ #

@card_group.command("delete")
@click.argument("note_ids", nargs=-1, type=int, required=True)
@click.option("--yes", "-y", is_flag=True, help="Skip confirmation.")
@click.pass_context
def card_delete(ctx: click.Context, note_ids: tuple[int, ...], yes: bool):
    """Delete notes by their IDs."""
    if not yes:
        click.confirm(f"  Delete {len(note_ids)} note(s)?", abort=True)
    client: AnkiClient = ctx.obj["client"]
    try:
        client.delete_notes(list(note_ids))
        success(f"{len(note_ids)} note(s) deleted.")
    except AnkiConnectError as e:
        error(str(e))
