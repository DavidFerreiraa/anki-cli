"""CLI commands for importing and exporting cards (CSV / JSON)."""

from __future__ import annotations

import csv
import json
import pathlib
from typing import Any

import click

from .client import AnkiClient, AnkiConnectError
from .helpers import success, error, info, header, warn


@click.group("io")
def io_group():
    """Import and export cards (CSV, JSON)."""


# ------------------------------------------------------------------ #
#  Import                                                              #
# ------------------------------------------------------------------ #

@io_group.command("import")
@click.argument("file", type=click.Path(exists=True, path_type=pathlib.Path))
@click.option("--deck", "-d", "deck_name", required=True, help="Target deck.")
@click.option("--model", "-m", "model_name", default="Basic", help="Note type.")
@click.option("--tags", "-t", default="", help="Tags to add to every imported card.")
@click.option("--allow-duplicate", is_flag=True, help="Allow duplicates.")
@click.pass_context
def io_import(
    ctx: click.Context,
    file: pathlib.Path,
    deck_name: str,
    model_name: str,
    tags: str,
    allow_duplicate: bool,
):
    """Import cards from a CSV or JSON file.

    CSV: first row = field names (must match model fields).
    JSON: array of objects with field names as keys.

    Examples:
      anki io import cards.csv --deck "Python::Basics"
      anki io import cards.json --deck German --model "Basic (and reversed)"
    """
    client: AnkiClient = ctx.obj["client"]

    # Validate model
    try:
        expected_fields = client.model_field_names(model_name)
    except AnkiConnectError as e:
        error(f"Model error: {e}")

    tag_list = [t.strip() for t in tags.split() if t.strip()]
    suffix = file.suffix.lower()

    # Parse file
    records: list[dict[str, str]] = []
    if suffix == ".csv":
        records = _parse_csv(file)
    elif suffix == ".json":
        records = _parse_json(file)
    else:
        error(f"Unsupported file format: {suffix}. Use .csv or .json")

    if not records:
        error("File contains no records.")

    # Validate fields
    file_fields = set(records[0].keys())
    expected_set = set(expected_fields)
    missing = expected_set - file_fields
    if missing:
        warn(f"File is missing fields: {', '.join(missing)}. They will be empty.")

    # Build notes
    notes: list[dict[str, Any]] = []
    for rec in records:
        fields = {f: rec.get(f, "") for f in expected_fields}
        notes.append({
            "deckName": deck_name,
            "modelName": model_name,
            "fields": fields,
            "tags": tag_list,
            "options": {"allowDuplicate": allow_duplicate},
        })

    header(f"Importing {len(notes)} card(s) into '{deck_name}'")

    try:
        results = client.add_notes(notes)
        added = sum(1 for r in results if r is not None)
        failed = len(results) - added
        success(f"{added} card(s) imported.")
        if failed:
            warn(f"{failed} card(s) failed (likely duplicates).")
    except AnkiConnectError as e:
        error(str(e))


def _parse_csv(path: pathlib.Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def _parse_json(path: pathlib.Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    error("JSON file must contain a top-level array of objects.")
    return []


# ------------------------------------------------------------------ #
#  Export                                                               #
# ------------------------------------------------------------------ #

@io_group.command("export")
@click.argument("query")
@click.argument("output", type=click.Path(path_type=pathlib.Path))
@click.option("--format", "-f", "fmt", type=click.Choice(["csv", "json"]), default=None, help="Output format (auto-detected from extension).")
@click.pass_context
def io_export(ctx: click.Context, query: str, output: pathlib.Path, fmt: str | None):
    """Export cards matching a query to CSV or JSON.

    Examples:
      anki io export "deck:Python" python_cards.csv
      anki io export "tag:verb" verbs.json
    """
    client: AnkiClient = ctx.obj["client"]

    if fmt is None:
        fmt = output.suffix.lstrip(".").lower()
    if fmt not in ("csv", "json"):
        error(f"Unknown format: {fmt}. Use csv or json.")

    try:
        note_ids = client.find_notes(query)
    except AnkiConnectError as e:
        error(str(e))

    if not note_ids:
        info(f"No notes match '{query}'.")
        return

    try:
        notes = client.notes_info(note_ids)
    except AnkiConnectError as e:
        error(str(e))

    header(f"Exporting {len(notes)} note(s)")

    records = []
    for n in notes:
        rec: dict[str, Any] = {"noteId": n["noteId"], "modelName": n.get("modelName", "")}
        for fname, fdata in n.get("fields", {}).items():
            rec[fname] = fdata.get("value", "")
        rec["tags"] = " ".join(n.get("tags", []))
        records.append(rec)

    if fmt == "json":
        with open(output, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
    else:
        if not records:
            error("Nothing to export.")
        fieldnames = list(records[0].keys())
        with open(output, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)

    success(f"Exported to {output}")
