from pathlib import Path
from playwright.sync_api import sync_playwright, BrowserContext, Page
from screens.auth import is_logged_in

PROFILE_DIR = Path(__file__).parent / "browser_profile"
MIXAMO_URL = "https://www.mixamo.com"

_pw = None
_context: BrowserContext = None
_page: Page = None


def _launch(headless: bool) -> Page:
    global _pw, _context, _page
    PROFILE_DIR.mkdir(exist_ok=True)
    _pw = sync_playwright().start()
    _context = _pw.chromium.launch_persistent_context(
        user_data_dir=str(PROFILE_DIR),
        headless=headless,
        viewport={"width": 1280, "height": 900},
    )
    _page = _context.new_page()
    return _page


def _close():
    global _pw, _context, _page
    try:
        if _context:
            _context.close()
    except Exception:
        pass
    try:
        if _pw:
            _pw.stop()
    except Exception:
        pass
    _pw = _context = _page = None


def _settle(page: Page):
    """Mixamo never reaches networkidle (constant analytics traffic); wait for render instead."""
    try:
        page.wait_for_load_state("load", timeout=5_000)
    except Exception:
        pass
    page.wait_for_timeout(1_500)


def _check_logged_in(page: Page) -> bool:
    page.goto(MIXAMO_URL, wait_until="domcontentloaded")
    _settle(page)
    try:
        url = page.evaluate("window.location.href")
        html = page.content()
        return is_logged_in(url, html)
    except Exception:
        return False


DEBUG = True  # set to False to run headless after login


def _find_logged_in_page():
    """Find an authenticated Mixamo page among all tabs (Adobe login may open new ones)."""
    global _page
    for p in _context.pages:
        try:
            url = p.evaluate("window.location.href")
            html = p.content()
        except Exception:
            continue
        if is_logged_in(url, html):
            _page = p
            return p
    return None


def start() -> Page:
    """Start browser. If not logged in, open a visible browser for login."""
    import time

    page = _launch(headless=False if DEBUG else True)

    if _check_logged_in(page):
        print("Session active.")
        return page

    if not DEBUG:
        _close()
        print("\nNot logged in. Opening browser for login...")
        page = _launch(headless=False)
        page.goto(MIXAMO_URL, wait_until="domcontentloaded")
        _settle(page)

    print("\nClick 'Log in' on Mixamo and complete the Adobe sign-in in the window that opens.")
    print("Do NOT close the browser until this script says the session is saved.")
    print("\nWaiting for login", end="", flush=True)

    deadline = time.monotonic() + 300  # 5 minutes
    while time.monotonic() < deadline:
        found = _find_logged_in_page()
        if found:
            print(" done.")
            try:
                found.reload(wait_until="domcontentloaded")
                _settle(found)
            except Exception:
                pass
            if not DEBUG:
                _close()
                print("Resuming in headless mode.")
                page = _launch(headless=True)
                page.goto(MIXAMO_URL, wait_until="domcontentloaded")
                _settle(page)
            return page
        time.sleep(1)
        print(".", end="", flush=True)

    print("\nTimed out. No authenticated Mixamo page was detected — rerun login.py and finish the whole flow.")
    try:
        with open(Path(__file__).parent / "page_dump.html", "w", encoding="utf-8") as f:
            f.write(_page.content() if _page else "")
        print("Last page dumped to page_dump.html")
    except Exception:
        pass
    raise TimeoutError("Login not detected")


def stop():
    _close()


def get_page() -> Page:
    return _page
