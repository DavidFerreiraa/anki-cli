"""Tests for the browse CLI commands."""


SAMPLE_NOTES = [
    {
        "noteId": 1,
        "modelName": "Basic",
        "fields": {
            "Front": {"value": "What is a list?", "order": 0},
            "Back": {"value": "An ordered collection", "order": 1},
        },
        "tags": ["python"],
    },
    {
        "noteId": 2,
        "modelName": "Basic",
        "fields": {
            "Front": {"value": "What is a dict?", "order": 0},
            "Back": {"value": "A key-value mapping", "order": 1},
        },
        "tags": ["python", "data-structures"],
    },
]


class TestBrowseSearch:
    def test_search_shows_results(self, run):
        run.dispatch["findNotes"] = lambda p: [1, 2]
        run.dispatch["notesInfo"] = lambda p: SAMPLE_NOTES
        result = run("browse", "search", "deck:Default")
        assert result.exit_code == 0
        assert "What is a list?" in result.output
        assert "What is a dict?" in result.output

    def test_search_no_results(self, run):
        run.dispatch["findNotes"] = lambda p: []
        result = run("browse", "search", "tag:nonexistent")
        assert result.exit_code == 0
        assert "No notes match" in result.output

    def test_search_with_tags(self, run):
        run.dispatch["findNotes"] = lambda p: [1]
        run.dispatch["notesInfo"] = lambda p: [SAMPLE_NOTES[0]]
        result = run("browse", "search", "tag:python", "--show-tags")
        assert result.exit_code == 0
        assert "python" in result.output


class TestBrowseShow:
    def test_show_note(self, run):
        run.dispatch["notesInfo"] = lambda p: [SAMPLE_NOTES[0]]
        result = run("browse", "show", "1")
        assert result.exit_code == 0
        assert "What is a list?" in result.output
        assert "An ordered collection" in result.output
        assert "[Front]" in result.output

    def test_show_not_found(self, run):
        run.dispatch["notesInfo"] = lambda p: []
        result = run("browse", "show", "999")
        assert result.exit_code != 0


class TestBrowseDeck:
    def test_browse_deck_by_name(self, run):
        run.dispatch["findNotes"] = lambda p: [1, 2]
        run.dispatch["notesInfo"] = lambda p: SAMPLE_NOTES
        result = run("browse", "deck", "Default")
        assert result.exit_code == 0
        assert "What is a list?" in result.output


class TestBrowseOpen:
    def test_open_browser(self, run):
        run.dispatch["guiBrowse"] = lambda p: []
        result = run("browse", "open", "deck:Default")
        assert result.exit_code == 0
        assert "Opened Anki browser" in result.output
