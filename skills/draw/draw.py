"""Open a blank canvas and keep a picture of what is drawn on it.

The picture is saved after every line. The script ends when the user presses
Done, or closes the canvas. After Done the canvas stays open, and running the
script with --again picks it back up. --reopen brings back one that was closed.
While the script runs, --add draws on the canvas and --show puts a picture of a
finished page, or a saved drawing, on it.

A drawing the user saves goes to the Draw folder in their Pictures. It is a normal
picture that also carries its lines, so the canvas can open it again.

The canvas is served from this computer to this computer only, at an address
nobody else can guess. Nothing is uploaded.
"""
import argparse
import base64
import html
import json
import mimetypes
import os
import queue
import secrets
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CANVAS = Path(__file__).with_name("canvas.html")
PNG = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 20_000_000
NARROWEST = 500        # pixels a browser window can be
UNOPENED = 60 * 60     # seconds a new canvas has to be opened
GRACE = 5              # seconds a closed canvas has to come back (a refresh)
GRACE_AGAIN = 20       # the same, for a canvas that is being picked back up
ANSWER = 30            # seconds the canvas has to draw what Claude adds

events = queue.Queue()
saving = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    key = picture = None      # set in main()
    pages = []                # a queue to every open page, the newest last
    drawn = False             # whether the page drew what it was sent
    answered = threading.Event()

    def do_GET(self):
        if self.path == f"/{self.key}/":
            self.reply(200, CANVAS.read_bytes())
        elif self.path == f"/{self.key}/alive":
            self.stay_connected()
        elif self.path == f"/{self.key}/saved":
            self.reply(200, json.dumps([path.name for path in saved()]).encode(), "application/json")
        elif self.path == f"/{self.key}/lines":
            with saving:
                lines = self.picture.with_name("lines.json")
                self.reply(200, lines.read_bytes() if lines.is_file() else b"", "application/json")
        else:
            self.reply_saved()

    def reply_saved(self):
        folder, _, name = self.path.rpartition("/")
        path = next((path for path in saved() if path.name == urllib.parse.unquote(name)), None)
        if folder != f"/{self.key}/saved" or not path:
            return self.reply(404)
        self.reply(200, path.read_bytes(), "image/png")

    def do_POST(self):
        path, _, query = self.path.partition("?")
        action = {f"/{self.key}/{name}": name for name in ("save", "drawn", "refused", "done", "add", "keep")}.get(path)
        size = int(self.headers.get("Content-Length") or 0)
        if not action or not 0 < size <= MAX_BYTES:
            return self.reply(404)
        body = self.rfile.read(size)
        if len(body) != size:
            return self.reply(400)
        if action == "add":
            return self.reply(204 if self.draw(body) else 409)
        if action == "refused":
            self.reply(204)
            return self.answer(False)
        size = query.partition("png=")[2]
        size = int(size) if size.isdecimal() else len(body)
        image, lines = body[:size], body[size:]
        if not image.startswith(PNG):
            return self.reply(400)
        if action == "keep":
            return self.reply(204 if lines and save(image, lines) else 400)
        with saving:
            keep(self.picture, image)
            self.picture.with_name("lines.json").write_bytes(lines)
        self.reply(204)
        if action != "save":
            self.answer(True)  # what Claude added is in this one
        events.put(action)

    def draw(self, shapes):
        """Pass shapes to the page, and wait for the picture that has them in it."""
        self.answered.clear()
        page, give_up = None, time.monotonic() + ANSWER
        while time.monotonic() < give_up:
            if page not in self.pages:  # it was closed, so the one behind it gets them
                if not self.pages:
                    return False
                page = self.pages[-1]
                page.put(shapes)
            if self.answered.wait(0.2):
                return Handler.drawn
        return False

    def answer(self, drawn):
        Handler.drawn = drawn
        self.answered.set()

    def stay_connected(self):
        """Hold a line to the page. It breaks when the page goes, however it goes."""
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        page = queue.Queue()
        self.pages.append(page)
        events.put("open")
        try:
            self.wfile.write(b"retry: 1000\n\n")
            while True:
                try:
                    self.wfile.write(b"data: " + page.get(timeout=1) + b"\n\n")
                except queue.Empty:
                    self.wfile.write(b":\n\n")
        except OSError:
            self.pages.remove(page)
            events.put("closed")

    def reply(self, status, body=b"", kind="text/html; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def keep(picture, image):
    """Swap in the new picture whole, so a half-written one is never read."""
    part = picture.with_suffix(".part")
    part.write_bytes(image)
    for attempt in range(20):
        try:
            return os.replace(part, picture)
        except PermissionError:  # Windows: it is being read right now
            time.sleep(0.05)
    raise OSError("the picture could not be saved")


def pictures():
    """Return the Draw folder in the user's own Pictures folder."""
    folder = ""
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as key:
                folder = os.path.expandvars(winreg.QueryValueEx(key, "My Pictures")[0])
        except OSError:
            pass
    elif shutil.which("xdg-user-dir"):
        folder = subprocess.run(["xdg-user-dir", "PICTURES"], capture_output=True, text=True).stdout.strip()
    return Path(folder or Path.home() / "Pictures", "Draw")


def saved():
    """Return the saved drawings, newest first."""
    return sorted(pictures().glob("drawing *.png"), reverse=True)


def save(image, lines):
    """Save a picture together with its lines, which sit in a part of the file that other apps skip."""
    part = b"drAw" + lines
    image = image[:-12] + struct.pack(">I", len(lines)) + part + struct.pack(">I", zlib.crc32(part)) + image[-12:]
    try:
        pictures().mkdir(parents=True, exist_ok=True)
        (pictures() / time.strftime("drawing %Y-%m-%d %H.%M.%S.png")).write_bytes(image)
    except OSError:
        return False
    return True


def wait(again):
    """Return True on Done, or False if the canvas was closed or never opened."""
    pages, give_up = 0, time.monotonic() + (GRACE_AGAIN if again else UNOPENED)
    while pages or time.monotonic() < give_up:
        try:
            action = events.get(timeout=1)
        except queue.Empty:
            continue
        if action == "done":
            return True
        if action in ("open", "closed"):
            pages += 1 if action == "open" else -1
            give_up = time.monotonic() + GRACE
    return False


def find_browser():
    """Return an installed browser that can take a picture of a page."""
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"):
        if shutil.which(name):
            return shutil.which(name)
    places = [Path("/Applications", f"{name}.app", "Contents/MacOS", name) for name in ("Google Chrome", "Microsoft Edge", "Chromium", "Brave Browser")]
    for folder in filter(None, map(os.environ.get, ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"))):
        places += [Path(folder, app) for app in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe", "BraveSoftware/Brave-Browser/Application/brave.exe")]
    return next((str(place) for place in places if place.is_file()), None)


def window_size(text):
    width, height = map(int, text.split("x"))
    return width, height


def refuses_frames(address):
    """Tell whether a page says it must not be put in a frame."""
    if not address.startswith("http"):
        return False
    try:
        with urllib.request.urlopen(address, timeout=10) as answer:
            headers = answer.headers
    except urllib.error.HTTPError as error:
        headers = error.headers
    except (OSError, ValueError):
        return False
    return bool(headers["X-Frame-Options"]) or "frame-ancestors" in (headers["Content-Security-Policy"] or "")


def photograph(address, size):
    """Return a picture of a page, taken by a browser nobody sees, with a profile of its own."""
    browser = find_browser()
    if not browser:
        sys.exit("No Chrome, Edge, Chromium or Brave here to take a picture of the page. Give --show an image file instead.")
    folder = Path(tempfile.mkdtemp(prefix="draw-page-"))
    (width, height), extra = size, []
    try:
        if width < NARROWEST and refuses_frames(address):
            width = NARROWEST
        elif width < NARROWEST:  # browsers cut a page off instead of going narrower, but a frame can be any width
            frame = folder / "frame.html"
            frame.write_text(
                '<!DOCTYPE html><body style="margin:0"><iframe style="display:block;margin:auto;border:0;background:#fff" '
                f'width="{width}" height="{height}" src="{html.escape(address)}"></iframe>', "utf-8")
            address, width, extra = frame.as_uri(), NARROWEST, ["--default-background-color=00000000"]
        subprocess.run([
            browser, "--headless=new", "--no-first-run", "--hide-scrollbars", "--virtual-time-budget=3000",
            f"--user-data-dir={folder / 'profile'}", f"--window-size={width},{height}", *extra,
            f"--screenshot={folder / 'page.png'}", address,
        ], timeout=60, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return (folder / "page.png").read_bytes()
    except (OSError, subprocess.TimeoutExpired):
        sys.exit("The browser did not take a picture of the page. Give --show an image file instead.")
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def show(picture, page, size):
    """Put a finished page, or an image of one, on the open canvas."""
    kind = mimetypes.guess_type(page)[0] or ""
    if page.startswith(("http://", "https://")):
        kind, image = "image/png", photograph(page, size)
    elif not Path(page).is_file():
        sys.exit("There is no such file.")
    elif kind.startswith("image/"):
        image = Path(page).read_bytes()
    else:
        kind, image = "image/png", photograph(Path(page).resolve().as_uri(), size)
    send(picture, [{"page": f"data:{kind};base64,{base64.b64encode(image).decode()}"}])


def add(picture):
    """Draw the shapes from standard input on the open canvas."""
    try:
        shapes = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    except ValueError:
        sys.exit("That is not valid JSON.")
    send(picture, shapes)


def send(picture, shapes):
    port, key = picture.with_name("canvas.txt").read_text().split()
    direct = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # this stays on the computer
    try:
        direct.open(f"http://127.0.0.1:{port}/{key}/add", json.dumps(shapes).encode()).close()
    except urllib.error.HTTPError:
        sys.exit("The canvas did not draw it. Check the shapes, and that the canvas is still open.")
    except OSError:
        sys.exit("The canvas is not running. Start it with --again first.")
    print("DRAWN: the picture has it too")


def main():
    options = argparse.ArgumentParser(description="Open a blank canvas and keep a picture of what is drawn on it.")
    options.add_argument("--no-browser", action="store_true", help="only print the address")
    options.add_argument("--again", metavar="PICTURE", type=Path, help="pick up a canvas that is still open")
    options.add_argument("--reopen", metavar="PICTURE", type=Path, help="bring back a canvas that was closed")
    options.add_argument("--add", metavar="PICTURE", type=Path, help="draw shapes on the open canvas")
    options.add_argument("--show", metavar=("PICTURE", "PAGE"), nargs=2, help="put a page (file, address or image) on the open canvas")
    options.add_argument("--size", default="1280x800", type=window_size, help="how big the page's window is, such as 390x844 for a phone")
    options = options.parse_args()

    if options.add:
        return add(options.add)
    if options.show:
        return show(Path(options.show[0]), options.show[1], options.size)
    if options.again:
        picture = options.again
        port, key = picture.with_name("canvas.txt").read_text().split()
    else:
        picture = options.reopen or Path(tempfile.mkdtemp(prefix="draw-")) / "drawing.png"
        port, key = 0, secrets.token_urlsafe(16)
    Handler.key, Handler.picture = key, picture

    server = ThreadingHTTPServer(("127.0.0.1", int(port)), Handler)
    picture.with_name("canvas.txt").write_text(f"{server.server_port} {key}")
    threading.Thread(target=server.serve_forever, daemon=True).start()

    address = f"http://127.0.0.1:{server.server_port}/{key}/"
    print(f"CANVAS: {address}\nPICTURE: {picture}", flush=True)
    if not options.again and not options.no_browser:
        webbrowser.open(address)

    if wait(options.again):
        print("DONE: the picture is ready")
    else:
        print("CLOSED: the canvas is gone")


if __name__ == "__main__":
    main()
