"""AnkiConnect API client.

This module handles all communication with AnkiConnect (the Anki plugin
that exposes a REST API on localhost:8765). Every action the CLI performs
goes through this client.

Key design decision: we keep this module completely independent of the CLI
layer so a future skill/plugin can import and use it directly.
"""

from __future__ import annotations

import json
import urllib.request
import urllib.error
from typing import Any


DEFAULT_URL = "http://localhost:8765"
ANKICONNECT_VERSION = 6


class AnkiConnectError(Exception):
    """Raised when AnkiConnect returns an error or is unreachable."""


class AnkiClient:
    """Thin wrapper around the AnkiConnect JSON API."""

    def __init__(self, url: str = DEFAULT_URL) -> None:
        self.url = url

    # ------------------------------------------------------------------ #
    #  Low-level transport                                                 #
    # ------------------------------------------------------------------ #

    def _invoke(self, action: str, **params: Any) -> Any:
        """Send a request to AnkiConnect and return the result.

        Raises AnkiConnectError on transport or API errors.
        """
        payload: dict[str, Any] = {
            "action": action,
            "version": ANKICONNECT_VERSION,
        }
        if params:
            payload["params"] = params

        request_data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.url,
            data=request_data,
            headers={"Content-Type": "application/json"},
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise AnkiConnectError(
                "Cannot connect to AnkiConnect. "
                "Make sure Anki is running and the AnkiConnect add-on is installed.\n"
                f"Details: {exc}"
            ) from exc

        if body.get("error"):
            raise AnkiConnectError(body["error"])
        return body.get("result")

    # ------------------------------------------------------------------ #
    #  Connection                                                          #
    # ------------------------------------------------------------------ #

    def ping(self) -> bool:
        """Return True if AnkiConnect is reachable."""
        try:
            self._invoke("version")
            return True
        except AnkiConnectError:
            return False

    def version(self) -> int:
        """Return the AnkiConnect version number."""
        return self._invoke("version")

    # ------------------------------------------------------------------ #
    #  Decks                                                               #
    # ------------------------------------------------------------------ #

    def deck_names(self) -> list[str]:
        """Return all deck names."""
        return self._invoke("deckNames")

    def deck_names_and_ids(self) -> dict[str, int]:
        """Return a mapping of deck name → deck id."""
        return self._invoke("deckNamesAndIds")

    def create_deck(self, name: str) -> int:
        """Create a deck (nested with '::' syntax). Returns the deck id."""
        return self._invoke("createDeck", deck=name)

    def delete_deck(self, name: str, cards_too: bool = True) -> None:
        """Delete a deck. If cards_too is True, also deletes contained cards."""
        self._invoke("deleteDecks", decks=[name], cardsToo=cards_too)

    def get_deck_stats(self, deck_names: list[str]) -> dict[str, Any]:
        """Return stats for the given decks (new, learn, review counts)."""
        return self._invoke("getDeckStats", decks=deck_names)

    # ------------------------------------------------------------------ #
    #  Models (note types)                                                 #
    # ------------------------------------------------------------------ #

    def model_names(self) -> list[str]:
        """Return all model (note type) names."""
        return self._invoke("modelNames")

    def model_field_names(self, model_name: str) -> list[str]:
        """Return field names for a given model."""
        return self._invoke("modelFieldNames", modelName=model_name)

    # ------------------------------------------------------------------ #
    #  Notes & Cards                                                       #
    # ------------------------------------------------------------------ #

    def add_note(
        self,
        deck: str,
        model: str,
        fields: dict[str, str],
        tags: list[str] | None = None,
        allow_duplicate: bool = False,
    ) -> int:
        """Add a single note. Returns the note id."""
        note: dict[str, Any] = {
            "deckName": deck,
            "modelName": model,
            "fields": fields,
            "tags": tags or [],
            "options": {
                "allowDuplicate": allow_duplicate,
            },
        }
        return self._invoke("addNote", note=note)

    def add_notes(self, notes: list[dict[str, Any]]) -> list[int | None]:
        """Add multiple notes at once. Returns a list of note ids (None on failure)."""
        return self._invoke("addNotes", notes=notes)

    def find_notes(self, query: str) -> list[int]:
        """Find note ids matching an Anki search query."""
        return self._invoke("findNotes", query=query)

    def notes_info(self, note_ids: list[int]) -> list[dict[str, Any]]:
        """Return detailed info for the given note ids."""
        return self._invoke("notesInfo", notes=note_ids)

    def update_note(self, note_id: int, fields: dict[str, str] | None = None, tags: list[str] | None = None) -> None:
        """Update an existing note's fields and/or tags."""
        note: dict[str, Any] = {"id": note_id}
        if fields:
            note["fields"] = fields
        if tags is not None:
            note["tags"] = tags
        self._invoke("updateNote", note=note)

    def delete_notes(self, note_ids: list[int]) -> None:
        """Delete notes by id."""
        self._invoke("deleteNotes", notes=note_ids)

    def find_cards(self, query: str) -> list[int]:
        """Find card ids matching an Anki search query."""
        return self._invoke("findCards", query=query)

    def cards_info(self, card_ids: list[int]) -> list[dict[str, Any]]:
        """Return detailed info for the given card ids."""
        return self._invoke("cardsInfo", cards=card_ids)

    # ------------------------------------------------------------------ #
    #  Tags                                                                #
    # ------------------------------------------------------------------ #

    def get_tags(self) -> list[str]:
        """Return all tags used in the collection."""
        return self._invoke("getTags")

    def add_tags(self, note_ids: list[int], tags: str) -> None:
        """Add space-separated tags to the given notes."""
        self._invoke("addTags", notes=note_ids, tags=tags)

    def remove_tags(self, note_ids: list[int], tags: str) -> None:
        """Remove space-separated tags from the given notes."""
        self._invoke("removeTags", notes=note_ids, tags=tags)

    def clear_unused_tags(self) -> None:
        """Remove tags not used by any notes."""
        self._invoke("clearUnusedTags")

    # ------------------------------------------------------------------ #
    #  Card actions                                                        #
    # ------------------------------------------------------------------ #

    def suspend_cards(self, card_ids: list[int]) -> bool:
        """Suspend cards by id."""
        return self._invoke("suspend", cards=card_ids)

    def unsuspend_cards(self, card_ids: list[int]) -> bool:
        """Unsuspend cards by id."""
        return self._invoke("unsuspend", cards=card_ids)

    def change_deck(self, card_ids: list[int], deck: str) -> None:
        """Move cards to a different deck."""
        self._invoke("changeDeck", cards=card_ids, deck=deck)

    # ------------------------------------------------------------------ #
    #  Sync                                                                #
    # ------------------------------------------------------------------ #

    def sync(self) -> None:
        """Trigger an AnkiWeb sync."""
        self._invoke("sync")

    # ------------------------------------------------------------------ #
    #  Media                                                               #
    # ------------------------------------------------------------------ #

    def store_media_file(self, filename: str, data: str | None = None, path: str | None = None) -> str:
        """Store a media file in Anki's media folder.

        Provide either base64 `data` or a local `path`.
        """
        params: dict[str, Any] = {"filename": filename}
        if data:
            params["data"] = data
        elif path:
            params["path"] = path
        return self._invoke("storeMediaFile", **params)

    def retrieve_media_file(self, filename: str) -> str:
        """Return the base64-encoded content of a media file."""
        return self._invoke("retrieveMediaFile", filename=filename)

    # ------------------------------------------------------------------ #
    #  GUI helpers                                                         #
    # ------------------------------------------------------------------ #

    def gui_browse(self, query: str) -> list[int]:
        """Open the Anki browser with the given search query."""
        return self._invoke("guiBrowse", query=query)

    def gui_current_card(self) -> dict[str, Any] | None:
        """Return the current card being reviewed, or None."""
        try:
            return self._invoke("guiCurrentCard")
        except AnkiConnectError:
            return None

    def gui_show_answer(self) -> bool:
        """Show the answer side of the current review card."""
        return self._invoke("guiShowAnswer")

    def gui_answer_card(self, ease: int) -> bool:
        """Answer the current review card. ease: 1=Again 2=Hard 3=Good 4=Easy."""
        return self._invoke("guiAnswerCard", ease=ease)
