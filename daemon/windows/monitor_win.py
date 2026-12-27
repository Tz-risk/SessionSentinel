import os
import sys
import time

import psutil
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

# Standard path for the Chrome cookies database on Windows
CHROME_NETWORK_DIR = os.path.expandvars(
    r"%LOCALAPPDATA%\Google\Chrome\User Data\Default\Network"
)
TARGET_FILE = "Cookies"

EXACT_TARGET_PATH = os.path.normcase(
    os.path.abspath(os.path.join(CHROME_NETWORK_DIR, TARGET_FILE))
)

AUTHORIZED_PROCS = {"chrome.exe", "msedge.exe"}


def _normalize(path: str) -> str:
    return os.path.normcase(os.path.abspath(path))


class CookieMonitorHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if _normalize(event.src_path) == _normalize(EXACT_TARGET_PATH):
            self.detect_unauthorized_access()

    def on_accessed(self, event):
        if _normalize(event.src_path) == _normalize(EXACT_TARGET_PATH):
            self.detect_unauthorized_access()

    def detect_unauthorized_access(self):
        target = _normalize(EXACT_TARGET_PATH)
        for proc in psutil.process_iter(["pid", "name"]):
            try:
                proc_name = (proc.info.get("name") or "").lower()
                if proc_name in AUTHORIZED_PROCS:
                    continue

                for f in proc.open_files():
                    if _normalize(f.path) == target:
                        print("\n[ALERT] Unauthorized infostealer read detected!")
                        print(
                            f" -> Process: {proc.info['name']} (PID: {proc.info['pid']})"
                        )
                        print(" -> Action: Attempting to terminate rogue process...")
                        proc.kill()
                        print(" -> Status: Process terminated successfully.\n")
                        break
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue


if __name__ == "__main__":
    print("[*] SessionSentinel OS Daemon (Windows) started.")
    print(f"[*] Monitoring exact target: {EXACT_TARGET_PATH}")

    if not os.path.exists(CHROME_NETWORK_DIR):
        print("[-] Target directory not found. Is Chrome installed?")
        sys.exit(1)

    event_handler = CookieMonitorHandler()
    observer = Observer()
    observer.schedule(event_handler, CHROME_NETWORK_DIR, recursive=False)
    observer.start()

    try:
        while True:
            event_handler.detect_unauthorized_access()
            time.sleep(0.5)
    except KeyboardInterrupt:
        observer.stop()
        print("\n[*] Shutting down daemon.")

    observer.join()
