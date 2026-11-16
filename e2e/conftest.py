"""Shared fixtures: start the app, API client, alert cleanup."""

import os
import shutil
import signal
import socket
import subprocess
import time
from pathlib import Path
from urllib.parse import urlparse

import pytest
from playwright.sync_api import Playwright

from utils.api_client import ApiClient
from utils.config import API_BASE_URL, BASE_URL

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STARTUP_TIMEOUT = 90  # seconds. The first "dotnet run" also builds the backend.


def is_up(url: str) -> bool:
    """Return True if something is listening on the host and port of the URL."""
    parsed = urlparse(url)
    try:
        with socket.create_connection((parsed.hostname, parsed.port), timeout=1):
            return True
    except OSError:
        return False


def wait_until_up(name: str, url: str, process: subprocess.Popen) -> None:
    """Wait until the service answers on its port.

    Raise an error if the process stops early or the timeout is reached.
    """
    deadline = time.time() + STARTUP_TIMEOUT
    while time.time() < deadline:
        if is_up(url):
            return
        if process.poll() is not None:
            raise RuntimeError(f"The {name} stopped while starting. Try starting it by hand to see the error.")
        time.sleep(1)
    raise RuntimeError(f"The {name} did not start within {STARTUP_TIMEOUT} seconds.")


@pytest.fixture(scope="session", autouse=True)
def app():
    """Start the backend and the frontend if they are not running.
    Only the processes started here are stopped at the end."""
    services = [
        ("backend", API_BASE_URL, ["dotnet", "run"], PROJECT_ROOT / "backend"),
        ("frontend", BASE_URL, ["npm", "run", "dev"], PROJECT_ROOT / "frontend"),
    ]
    started = []
    try:
        for name, url, command, folder in services:
            if is_up(url):
                continue
            if shutil.which(command[0]) is None:
                raise RuntimeError(f"'{command[0]}' is needed to start the {name} and must be on PATH.")
            # New session, so we can stop the command and the processes it starts.
            process = subprocess.Popen(
                command, cwd=folder, start_new_session=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            started.append(process)
            wait_until_up(name, url, process)
        yield
    finally:
        for process in started:
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass


@pytest.fixture(scope="session")
def api_context(playwright: Playwright):
    """One Playwright request context for the whole run, pointed at the backend."""
    context = playwright.request.new_context(base_url=API_BASE_URL)
    yield context
    context.dispose()


@pytest.fixture
def api(api_context):
    """API client. Alerts created through it are deleted after the test."""
    client = ApiClient(api_context)
    yield client
    for alert_id in client.created_ids:
        client.delete_alert(alert_id)
