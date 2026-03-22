"""Tests for top-level CLI commands (ping, sync, models, quick)."""


class TestPing:
    def test_ping_success(self, run):
        result = run("ping")
        assert result.exit_code == 0
        assert "AnkiConnect is running" in result.output


class TestSync:
    def test_sync(self, run):
        run.dispatch["sync"] = None
        result = run("sync")
        assert result.exit_code == 0
        assert "Sync triggered" in result.output


class TestModels:
    def test_models_lists_all(self, run):
        result = run("models")
        assert result.exit_code == 0
        assert "Basic" in result.output
        assert "Cloze" in result.output
        assert "Front" in result.output
        assert "Back" in result.output


class TestQuickAdd:
    def test_quick_add(self, run):
        run.dispatch["addNote"] = lambda p: 999
        result = run("quick", "What is Python?", "A language", "-d", "Default")
        assert result.exit_code == 0
        assert "Card added" in result.output
        assert "999" in result.output
