"""Tests for the card CLI commands."""


class TestCardAdd:
    def test_add_with_all_flags(self, run):
        run.dispatch["addNote"] = lambda p: 555
        result = run(
            "card", "add",
            "--deck", "Default",
            "--front", "What is Python?",
            "--back", "A programming language",
            "--tags", "python basics",
        )
        assert result.exit_code == 0
        assert "added" in result.output
        assert "555" in result.output

    def test_add_interactive_prompts(self, run):
        run.dispatch["addNote"] = lambda p: 556
        # Simulate: pick deck #1, then enter front, then enter back
        result = run("card", "add", input="1\nWhat is 2+2?\n4\n")
        assert result.exit_code == 0
        assert "added" in result.output


class TestCardDelete:
    def test_delete_with_yes(self, run):
        run.dispatch["deleteNotes"] = None
        result = run("card", "delete", "100", "200", "--yes")
        assert result.exit_code == 0
        assert "deleted" in result.output

    def test_delete_prompts(self, run):
        run.dispatch["deleteNotes"] = None
        result = run("card", "delete", "100", input="y\n")
        assert result.exit_code == 0


class TestCardBatch:
    def test_batch_add_one_then_stop(self, run):
        run.dispatch["addNote"] = lambda p: 600
        # Enter front, back, then empty front to stop
        result = run(
            "card", "batch",
            "--deck", "Default",
            input="Hello\nWorld\n\n",
        )
        assert result.exit_code == 0
        assert "1 card(s) added" in result.output

    def test_batch_add_multiple(self, run):
        counter = {"n": 700}

        def _add(p):
            counter["n"] += 1
            return counter["n"]

        run.dispatch["addNote"] = _add
        result = run(
            "card", "batch",
            "--deck", "Default",
            input="Q1\nA1\nQ2\nA2\n\n",
        )
        assert result.exit_code == 0
        assert "2 card(s) added" in result.output
