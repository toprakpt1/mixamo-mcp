#!/usr/bin/env python3
"""Log into Mixamo once with a visible browser; the session is saved in browser_profile/."""
import browser


def main():
    print("Opening Chromium. On the Mixamo page, click 'Log in' and finish the Adobe sign-in.")
    print("Stay on mixamo.com until the script confirms the session — then it closes the browser.")
    try:
        page = browser.start()
    except TimeoutError:
        print("Login was not detected. Run login.py again and complete the redirect back to Mixamo.")
        return
    print(f"Session active and saved ({page.url}). Closing browser.")
    browser.stop()


if __name__ == "__main__":
    main()
