import os
import signal
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "daemon" / "windows"))
sys.path.insert(0, str(ROOT / "daemon" / "linux"))

import monitor_linux
import monitor_win


def _mock_proc(pid, name, open_paths):
    proc = MagicMock()
    proc.info = {"pid": pid, "name": name, "exe": f"/usr/bin/{name}"}
    proc.open_files.return_value = [SimpleNamespace(path=p) for p in open_paths]
    return proc


def test_windows_daemon_kills_rogue_reader(tmp_path, monkeypatch):
    chrome_cookies = tmp_path / "Chrome" / "Cookies"
    target = os.path.normcase(os.path.abspath(str(chrome_cookies)))
    monkeypatch.setattr(monitor_win, "EXACT_TARGET_PATH", target)

    rogue = _mock_proc(26840, "python.exe", [str(chrome_cookies)])
    handler = monitor_win.CookieMonitorHandler()
    with patch.object(monitor_win.psutil, "process_iter", return_value=[rogue]):
        handler.detect_unauthorized_access()

    rogue.kill.assert_called_once()


def test_windows_daemon_ignores_chrome_and_electron_apps(tmp_path, monkeypatch):
    chrome_cookies = tmp_path / "Chrome" / "Cookies"
    vscode_cookies = tmp_path / "VSCode" / "Cookies"
    target = os.path.normcase(os.path.abspath(str(chrome_cookies)))
    monkeypatch.setattr(monitor_win, "EXACT_TARGET_PATH", target)

    chrome = _mock_proc(1001, "chrome.exe", [str(chrome_cookies)])
    vscode = _mock_proc(2002, "Code.exe", [str(vscode_cookies)])
    handler = monitor_win.CookieMonitorHandler()

    with patch.object(monitor_win.psutil, "process_iter", return_value=[chrome, vscode]):
        handler.detect_unauthorized_access()

    chrome.kill.assert_not_called()
    vscode.kill.assert_not_called()


@pytest.mark.skipif(sys.platform == "win32", reason="SIGKILL is Unix-only")
def test_linux_daemon_sends_sigkill_to_rogue_reader(tmp_path, monkeypatch):
    chrome_cookies = tmp_path / "google-chrome" / "Cookies"
    target = os.path.abspath(str(chrome_cookies))
    monkeypatch.setattr(monitor_linux, "EXACT_TARGET_PATH", target)

    rogue = _mock_proc(4242, "python3", [str(chrome_cookies)])
    with (
        patch.object(monitor_linux.psutil, "process_iter", return_value=[rogue]),
        patch.object(monitor_linux.os, "kill") as mock_kill,
    ):
        monitor_linux.scan_and_kill_rogue_processes()

    mock_kill.assert_called_once_with(4242, signal.SIGKILL)
