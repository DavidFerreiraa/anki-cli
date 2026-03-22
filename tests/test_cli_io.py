"""Tests for the import/export CLI commands."""

import json
import os
import tempfile

SAMPLE_NOTES = [
    {
        "noteId": 1,
        "modelName": "Basic",
        "fields": {
            "Front": {"value": "Hello", "order": 0},
            "Back": {"value": "World", "order": 1},
        },
        "tags": ["test"],
    },
]


class TestImportCSV:
    def test_import_csv(self, run, tmp_path):
        csv_file = tmp_path / "cards.csv"
        csv_file.write_text("Front,Back\nHello,World\nFoo,Bar\n")

        run.dispatch["addNotes"] = lambda p: [1, 2]
        result = run("io", "import", str(csv_file), "--deck", "Default")
        assert result.exit_code == 0
        assert "2 card(s) imported" in result.output

    def test_import_csv_with_failures(self, run, tmp_path):
        csv_file = tmp_path / "cards.csv"
        csv_file.write_text("Front,Back\nHello,World\nDup,Dup\n")

        run.dispatch["addNotes"] = lambda p: [1, None]
        result = run("io", "import", str(csv_file), "--deck", "Default")
        assert result.exit_code == 0
        assert "1 card(s) imported" in result.output
        assert "1 card(s) failed" in result.output


class TestImportJSON:
    def test_import_json(self, run, tmp_path):
        json_file = tmp_path / "cards.json"
        data = [{"Front": "Q1", "Back": "A1"}, {"Front": "Q2", "Back": "A2"}]
        json_file.write_text(json.dumps(data))

        run.dispatch["addNotes"] = lambda p: [10, 11]
        result = run("io", "import", str(json_file), "--deck", "Default")
        assert result.exit_code == 0
        assert "2 card(s) imported" in result.output


class TestExportCSV:
    def test_export_csv(self, run, tmp_path):
        run.dispatch["findNotes"] = lambda p: [1]
        run.dispatch["notesInfo"] = lambda p: SAMPLE_NOTES

        out = tmp_path / "export.csv"
        result = run("io", "export", "deck:Default", str(out))
        assert result.exit_code == 0
        assert "Exported" in result.output
        content = out.read_text()
        assert "Hello" in content
        assert "World" in content


class TestExportJSON:
    def test_export_json(self, run, tmp_path):
        run.dispatch["findNotes"] = lambda p: [1]
        run.dispatch["notesInfo"] = lambda p: SAMPLE_NOTES

        out = tmp_path / "export.json"
        result = run("io", "export", "deck:Default", str(out))
        assert result.exit_code == 0
        data = json.loads(out.read_text())
        assert len(data) == 1
        assert data[0]["Front"] == "Hello"

    def test_export_no_results(self, run, tmp_path):
        run.dispatch["findNotes"] = lambda p: []
        out = tmp_path / "export.json"
        result = run("io", "export", "tag:nothing", str(out))
        assert result.exit_code == 0
        assert "No notes match" in result.output
