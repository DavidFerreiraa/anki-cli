"""Tests for the AnkiConnect API client."""

from anki_cli.client import AnkiClient, AnkiConnectError
import pytest


class TestClientConnection:
    def test_ping_returns_true(self, client: AnkiClient):
        assert client.ping() is True

    def test_ping_returns_false_on_bad_url(self):
        bad = AnkiClient(url="http://127.0.0.1:1")
        assert bad.ping() is False

    def test_version(self, client: AnkiClient):
        assert client.version() == 6


class TestClientDecks:
    def test_deck_names(self, client: AnkiClient):
        names = client.deck_names()
        assert "Default" in names
        assert "Python::Basics" in names

    def test_deck_names_and_ids(self, client: AnkiClient):
        mapping = client.deck_names_and_ids()
        assert isinstance(mapping, dict)
        assert mapping["Default"] == 1

    def test_create_deck(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["createDeck"] = lambda p: 42
        deck_id = client.create_deck("NewDeck")
        assert deck_id == 42

    def test_delete_deck(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["deleteDecks"] = None
        client.delete_deck("Default")  # should not raise


class TestClientModels:
    def test_model_names(self, client: AnkiClient):
        models = client.model_names()
        assert "Basic" in models
        assert "Cloze" in models

    def test_model_field_names(self, client: AnkiClient):
        fields = client.model_field_names("Basic")
        assert fields == ["Front", "Back"]


class TestClientNotes:
    def test_add_note(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["addNote"] = lambda p: 12345
        note_id = client.add_note(
            deck="Default",
            model="Basic",
            fields={"Front": "Q", "Back": "A"},
        )
        assert note_id == 12345

    def test_find_notes(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["findNotes"] = lambda p: [1, 2, 3]
        ids = client.find_notes("deck:Default")
        assert ids == [1, 2, 3]

    def test_notes_info(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["notesInfo"] = lambda p: [
            {
                "noteId": 1,
                "modelName": "Basic",
                "fields": {
                    "Front": {"value": "Hello", "order": 0},
                    "Back": {"value": "World", "order": 1},
                },
                "tags": ["test"],
            }
        ]
        notes = client.notes_info([1])
        assert len(notes) == 1
        assert notes[0]["noteId"] == 1

    def test_delete_notes(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["deleteNotes"] = None
        client.delete_notes([1, 2])  # should not raise

    def test_add_notes_batch(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["addNotes"] = lambda p: [100, 101, None]
        results = client.add_notes([
            {"deckName": "Default", "modelName": "Basic", "fields": {"Front": "A", "Back": "B"}, "tags": []},
            {"deckName": "Default", "modelName": "Basic", "fields": {"Front": "C", "Back": "D"}, "tags": []},
            {"deckName": "Default", "modelName": "Basic", "fields": {"Front": "A", "Back": "B"}, "tags": []},
        ])
        assert results == [100, 101, None]


class TestClientTags:
    def test_get_tags(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["getTags"] = ["verb", "noun", "grammar"]
        tags = client.get_tags()
        assert "verb" in tags

    def test_add_tags(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["addTags"] = None
        client.add_tags([1, 2], "new-tag")

    def test_remove_tags(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["removeTags"] = None
        client.remove_tags([1], "old-tag")

    def test_clear_unused_tags(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["clearUnusedTags"] = None
        client.clear_unused_tags()


class TestClientCards:
    def test_find_cards(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["findCards"] = lambda p: [10, 20]
        cards = client.find_cards("is:due")
        assert cards == [10, 20]

    def test_suspend_unsuspend(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["suspend"] = True
        dispatch["unsuspend"] = True
        assert client.suspend_cards([10]) is True
        assert client.unsuspend_cards([10]) is True

    def test_change_deck(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["changeDeck"] = None
        client.change_deck([10, 20], "NewDeck")


class TestClientErrorHandling:
    def test_unreachable_raises(self):
        bad = AnkiClient(url="http://127.0.0.1:1")
        with pytest.raises(AnkiConnectError, match="Cannot connect"):
            bad.deck_names()

    def test_api_error_raises(self, client: AnkiClient, fake_anki):
        _, dispatch = fake_anki
        dispatch["findNotes"] = lambda p: (_ for _ in ()).throw(
            Exception("invalid query")
        )
        with pytest.raises(AnkiConnectError):
            client.find_notes("bad query")
