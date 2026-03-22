"""Tests for the stats CLI commands."""


SAMPLE_STATS = {
    "1": {"name": "Default", "new_count": 5, "learn_count": 2, "review_count": 10, "total_in_deck": 50},
    "2": {"name": "Python", "new_count": 0, "learn_count": 0, "review_count": 0, "total_in_deck": 30},
}


class TestStatsOverview:
    def test_overview_shows_all(self, run):
        run.dispatch["getDeckStats"] = lambda p: SAMPLE_STATS
        result = run("stats", "overview")
        assert result.exit_code == 0
        assert "Default" in result.output
        assert "50" in result.output

    def test_overview_single_deck(self, run):
        run.dispatch["getDeckStats"] = lambda p: {
            "1": SAMPLE_STATS["1"],
        }
        result = run("stats", "overview", "Default")
        assert result.exit_code == 0
        assert "Default" in result.output


class TestStatsDue:
    def test_due_shows_decks_with_due_cards(self, run):
        run.dispatch["getDeckStats"] = lambda p: SAMPLE_STATS
        result = run("stats", "due")
        assert result.exit_code == 0
        assert "Default" in result.output
        # Python has 0 due, should not appear
        # (it won't because due = 0)

    def test_due_all_caught_up(self, run):
        run.dispatch["getDeckStats"] = lambda p: {
            "1": {"name": "Default", "new_count": 0, "learn_count": 0, "review_count": 0, "total_in_deck": 10},
        }
        result = run("stats", "due")
        assert result.exit_code == 0
        assert "caught up" in result.output


class TestStatsCount:
    def test_count_with_query(self, run):
        run.dispatch["findCards"] = lambda p: [1, 2, 3]
        result = run("stats", "count", "tag:python")
        assert result.exit_code == 0
        assert "3" in result.output

    def test_count_total(self, run):
        run.dispatch["findCards"] = lambda p: list(range(100))
        result = run("stats", "count")
        assert result.exit_code == 0
        assert "100" in result.output
