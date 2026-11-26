#!/usr/bin/env python3
"""Log into Mixamo once with a visible browser; the session is saved in browser_profile/."""
import browser


def main():
    print("Opening Chromium. Log in to Mixamo in the window that appears...")
    page = browser.start()
    print(f"Session active ({page.url}). Closing browser.")
    browser.stop()


if __name__ == "__main__":
    main()
