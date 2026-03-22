"""Tests for the deck CLI commands."""


class TestDeckList:
    def test_list_shows_decks(self, run):
        result = run("deck", "list")
        assert result.exit_code == 0
        assert "Default" in result.output
        assert "Python::Basics" in result.output
        assert "German" in result.output


class TestDeckCreate:
    def test_create_deck(self, run):
        run.dispatch["createDeck"] = lambda p: 99
        result = run("deck", "create", "NewDeck")
        assert result.exit_code == 0
        assert "NewDeck" in result.output
        assert "created" in result.output


class TestDeckDelete:
    def test_delete_deck_with_yes(self, run):
        run.dispatch["deleteDecks"] = None
        result = run("deck", "delete", "Default", "--yes")
        assert result.exit_code == 0
        assert "deleted" in result.output

    def test_delete_deck_prompts_confirmation(self, run):
        run.dispatch["deleteDecks"] = None
        result = run("deck", "delete", "Default", input="y\n")
        assert result.exit_code == 0


class TestDeckStats:
    def test_stats_all_decks(self, run):
        run.dispatch["getDeckStats"] = lambda p: {
            "1": {"name": "Default", "new_count": 5, "learn_count": 2, "review_count": 10, "total_in_deck": 50},
            "2": {"name": "Python::Basics", "new_count": 0, "learn_count": 0, "review_count": 3, "total_in_deck": 20},
        }
        result = run("deck", "stats")
        assert result.exit_code == 0
        assert "Default" in result.output
        assert "50" in result.output

    def test_stats_single_deck(self, run):
        run.dispatch["getDeckStats"] = lambda p: {
            "1": {"name": "Default", "new_count": 5, "learn_count": 2, "review_count": 10, "total_in_deck": 50},
        }
        result = run("deck", "stats", "Default")
        assert result.exit_code == 0
        assert "Default" in result.output
