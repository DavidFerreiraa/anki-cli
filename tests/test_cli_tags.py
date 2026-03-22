"""Tests for the tag CLI commands."""


class TestTagList:
    def test_list_tags(self, run):
        run.dispatch["getTags"] = ["grammar", "noun", "verb"]
        result = run("tag", "list")
        assert result.exit_code == 0
        assert "grammar" in result.output
        assert "verb" in result.output

    def test_list_no_tags(self, run):
        run.dispatch["getTags"] = []
        result = run("tag", "list")
        assert result.exit_code == 0
        assert "No tags" in result.output


class TestTagAdd:
    def test_add_tags(self, run):
        run.dispatch["findNotes"] = lambda p: [1, 2, 3]
        run.dispatch["addTags"] = None
        result = run("tag", "add", "new-tag", "deck:Default")
        assert result.exit_code == 0
        assert "Added" in result.output
        assert "3" in result.output

    def test_add_tags_no_match(self, run):
        run.dispatch["findNotes"] = lambda p: []
        result = run("tag", "add", "tag", "deck:empty")
        assert result.exit_code == 0
        assert "No notes match" in result.output


class TestTagRemove:
    def test_remove_tags(self, run):
        run.dispatch["findNotes"] = lambda p: [1]
        run.dispatch["removeTags"] = None
        result = run("tag", "remove", "old-tag", "deck:Default")
        assert result.exit_code == 0
        assert "Removed" in result.output


class TestTagClean:
    def test_clean_tags(self, run):
        run.dispatch["clearUnusedTags"] = None
        result = run("tag", "clean")
        assert result.exit_code == 0
        assert "cleared" in result.output
