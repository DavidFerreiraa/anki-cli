"""Shared helpers for the CLI: formatting, colours, interactive prompts."""

from __future__ import annotations

import sys
from typing import Any

import click


# ------------------------------------------------------------------ #
#  Colours & styles                                                    #
# ------------------------------------------------------------------ #

def success(msg: str) -> None:
    click.secho(f"✓ {msg}", fg="green")


def error(msg: str, exit_code: int = 1) -> None:
    click.secho(f"✗ {msg}", fg="red", err=True)
    if exit_code:
        sys.exit(exit_code)


def warn(msg: str) -> None:
    click.secho(f"⚠ {msg}", fg="yellow", err=True)


def info(msg: str) -> None:
    click.echo(f"  {msg}")


def header(msg: str) -> None:
    click.secho(f"\n  {msg}", fg="cyan", bold=True)


def dim(msg: str) -> str:
    return click.style(msg, dim=True)


# ------------------------------------------------------------------ #
#  Table rendering                                                     #
# ------------------------------------------------------------------ #

def print_table(rows: list[list[str]], headers: list[str] | None = None) -> None:
    """Print a simple aligned table to stdout."""
    all_rows = [headers] + rows if headers else rows
    if not all_rows:
        return

    col_widths = [
        max(len(str(row[i])) for row in all_rows)
        for i in range(len(all_rows[0]))
    ]

    def fmt_row(row: list[str]) -> str:
        cells = [str(cell).ljust(w) for cell, w in zip(row, col_widths)]
        return "  " + "  ".join(cells)

    if headers:
        click.echo(fmt_row(headers))
        click.echo("  " + "  ".join("─" * w for w in col_widths))

    for row in rows:
        click.echo(fmt_row(row))


# ------------------------------------------------------------------ #
#  Interactive pickers                                                 #
# ------------------------------------------------------------------ #

def pick_deck(client: Any, prompt: str = "Deck") -> str:
    """Interactively pick a deck from available decks."""
    decks = sorted(client.deck_names())
    if not decks:
        error("No decks found in Anki.")
    click.echo()
    for i, d in enumerate(decks, 1):
        click.echo(f"  {click.style(str(i), fg='cyan')}. {d}")
    click.echo()
    idx = click.prompt(f"  {prompt} (number)", type=click.IntRange(1, len(decks)))
    return decks[idx - 1]


def pick_model(client: Any, prompt: str = "Note type") -> str:
    """Interactively pick a model (note type)."""
    models = sorted(client.model_names())
    if not models:
        error("No note types found in Anki.")
    click.echo()
    for i, m in enumerate(models, 1):
        click.echo(f"  {click.style(str(i), fg='cyan')}. {m}")
    click.echo()
    idx = click.prompt(f"  {prompt} (number)", type=click.IntRange(1, len(models)))
    return models[idx - 1]


def truncate(text: str, length: int = 60) -> str:
    """Truncate text to a max length, adding ellipsis if needed."""
    text = text.replace("\n", " ").strip()
    if len(text) <= length:
        return text
    return text[: length - 1] + "…"
