"""Shared fixtures: a fake AnkiConnect server and a pre-configured CLI runner."""

from __future__ import annotations

import json
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
from typing import Any

import pytest
from click.testing import CliRunner

from anki_cli.client import AnkiClient
from anki_cli.cli import cli


# ------------------------------------------------------------------ #
#  Fake AnkiConnect server                                             #
# ------------------------------------------------------------------ #

_NOT_SET = object()  # sentinel to distinguish "None result" from "not registered"


class FakeAnkiHandler(BaseHTTPRequestHandler):
    """Responds to AnkiConnect JSON requests using a dispatch table."""

    # Class-level dispatch: action_name -> callable(params) -> result
    dispatch: dict[str, Any] = {}

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode())
        action = body.get("action", "")
        params = body.get("params", {})

        handler = self.dispatch.get(action, _NOT_SET)
        if handler is _NOT_SET:
            self._respond({"result": None, "error": f"unsupported action: {action}"})
            return

        try:
            result = handler(params) if callable(handler) else handler
            self._respond({"result": result, "error": None})
        except Exception as e:
            self._respond({"result": None, "error": str(e)})

    def _respond(self, body: dict):
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        pass  # silence request logs during tests


@pytest.fixture()
def fake_anki():
    """Start a fake AnkiConnect HTTP server; returns (url, dispatch_dict).

    Modify `dispatch` to control what the fake server returns for each action.
    """
    # Reset dispatch for each test
    FakeAnkiHandler.dispatch = {
        "version": 6,
        "deckNames": ["Default", "Python::Basics", "German"],
        "deckNamesAndIds": {"Default": 1, "Python::Basics": 2, "German": 3},
        "modelNames": ["Basic", "Basic (and reversed card)", "Cloze"],
        "modelFieldNames": lambda p: {
            "Basic": ["Front", "Back"],
            "Basic (and reversed card)": ["Front", "Back"],
            "Cloze": ["Text", "Extra"],
        }.get(p.get("modelName"), []),
    }

    server = HTTPServer(("127.0.0.1", 0), FakeAnkiHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    url = f"http://127.0.0.1:{port}"
    yield url, FakeAnkiHandler.dispatch

    server.shutdown()


@pytest.fixture()
def client(fake_anki) -> AnkiClient:
    """A ready-to-use AnkiClient pointing at the fake server."""
    url, _ = fake_anki
    return AnkiClient(url=url)


@pytest.fixture()
def run(fake_anki):
    """Returns a helper to invoke CLI commands against the fake server."""
    url, dispatch = fake_anki
    runner = CliRunner()

    def _run(*args: str, input: str | None = None):
        return runner.invoke(cli, ["--url", url, *args], input=input, catch_exceptions=False)

    _run.dispatch = dispatch
    return _run
