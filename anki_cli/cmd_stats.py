"""CLI commands for study stats and reports."""

from __future__ import annotations

import click

from .client import AnkiClient, AnkiConnectError
from .helpers import error, header, info, print_table, dim


@click.group("stats")
def stats_group():
    """View study statistics and reports."""


@stats_group.command("overview")
@click.argument("deck_name", required=False)
@click.pass_context
def stats_overview(ctx: click.Context, deck_name: str | None):
    """Show an overview of due cards across decks."""
    client: AnkiClient = ctx.obj["client"]
    try:
        if deck_name:
            names = [deck_name]
        else:
            names = sorted(client.deck_names())

        stats = client.get_deck_stats(names)
    except AnkiConnectError as e:
        error(str(e))

    header("Study Overview")

    total_new = total_learn = total_review = total_cards = 0
    rows = []
    for _did, s in sorted(stats.items(), key=lambda x: x[1].get("name", "")):
        new = s.get("new_count", 0)
        learn = s.get("learn_count", 0)
        review = s.get("review_count", 0)
        total = s.get("total_in_deck", 0)
        due = new + learn + review

        total_new += new
        total_learn += learn
        total_review += review
        total_cards += total

        if total == 0 and not deck_name:
            continue  # skip empty decks in global view

        rows.append([
            s.get("name", "?"),
            str(new),
            str(learn),
            str(review),
            click.style(str(due), fg="yellow" if due > 0 else "green"),
            str(total),
        ])

    print_table(rows, headers=["Deck", "New", "Learn", "Review", "Due", "Total"])

    click.echo()
    total_due = total_new + total_learn + total_review
    due_color = "yellow" if total_due > 0 else "green"
    info(f"Total cards: {total_cards}")
    info(f"Total due:   {click.style(str(total_due), fg=due_color)}")
    click.echo()


@stats_group.command("due")
@click.pass_context
def stats_due(ctx: click.Context):
    """Show only decks with cards due today."""
    client: AnkiClient = ctx.obj["client"]
    try:
        names = sorted(client.deck_names())
        stats = client.get_deck_stats(names)
    except AnkiConnectError as e:
        error(str(e))

    header("Decks With Due Cards")
    rows = []
    for _did, s in sorted(stats.items(), key=lambda x: x[1].get("name", "")):
        new = s.get("new_count", 0)
        learn = s.get("learn_count", 0)
        review = s.get("review_count", 0)
        due = new + learn + review
        if due > 0:
            rows.append([s.get("name", "?"), str(due)])

    if rows:
        print_table(rows, headers=["Deck", "Due"])
    else:
        info("No cards due! You're all caught up.")
    click.echo()


@stats_group.command("count")
@click.argument("query", default="")
@click.pass_context
def stats_count(ctx: click.Context, query: str):
    """Count cards matching a query (or total if no query)."""
    client: AnkiClient = ctx.obj["client"]
    try:
        if query:
            cards = client.find_cards(query)
            info(f"Cards matching '{query}': {len(cards)}")
        else:
            decks = client.deck_names()
            all_cards = client.find_cards("deck:*")
            info(f"Total decks: {len(decks)}")
            info(f"Total cards: {len(all_cards)}")
    except AnkiConnectError as e:
        error(str(e))
