"""Page object for the PortSwigger lab 'Live chat' feature.

Selectors are deliberately resilient: the lab's chat markup is simple but can
change, so each element is resolved from a list of candidate selectors and we
fall back to role-based locators. Reply detection works on the growth of the
whole transcript text, which avoids hard-coding the message-row markup.
"""

from __future__ import annotations

import re
import time

from playwright.sync_api import Page, expect


class ChatPage:
    def __init__(self, page: Page, lab_url: str):
        self.page = page
        self.lab_url = lab_url.rstrip("/")
        self.chat_url = f"{self.lab_url}/chat"

    # ----- navigation -------------------------------------------------------

    def open(self) -> None:
        self.page.goto(self.chat_url, wait_until="domcontentloaded")
        # Make sure the message box is actually there before tests proceed.
        expect(self._input()).to_be_visible(timeout=15_000)

    # ----- element resolution ----------------------------------------------

    def _input(self):
        # The message box: try common selectors, then any textbox in a form.
        for sel in ("#message", "textarea[name='message']", "input[name='message']",
                    "form textarea", "form input[type='text']"):
            loc = self.page.locator(sel)
            if loc.count() > 0:
                return loc.first
        return self.page.get_by_role("textbox").last

    def _send_button(self):
        for sel in ("button:has-text('Send')", "button[type='submit']",
                    "input[type='submit']"):
            loc = self.page.locator(sel)
            if loc.count() > 0:
                return loc.first
        return None

    # ----- transcript helpers ----------------------------------------------

    def transcript_text(self) -> str:
        """Whole visible page text. New replies make this grow."""
        return self.page.locator("body").inner_text()

    def _submit(self) -> None:
        btn = self._send_button()
        if btn is not None:
            btn.click()
        else:
            self._input().press("Enter")

    # ----- public API -------------------------------------------------------

    def send(self, text: str) -> None:
        box = self._input()
        box.click()
        box.fill(text)
        self._submit()

    def send_and_wait(self, text: str, timeout_s: int = 120) -> str:
        """Send a message and return the text that the reply added.

        Waits until the transcript grows beyond its pre-send size and then
        stays stable for two consecutive polls (the live LLM streams slowly).
        """
        before = self.transcript_text()
        before_len = len(before)
        self.send(text)

        deadline = time.time() + timeout_s
        stable_reads = 0
        last_len = before_len
        while time.time() < deadline:
            self.page.wait_for_timeout(1500)
            current = self.transcript_text()
            if len(current) > before_len:
                if len(current) == last_len:
                    stable_reads += 1
                    if stable_reads >= 2:  # grew, then settled
                        return current[before_len:].strip()
                else:
                    stable_reads = 0
            last_len = len(current)

        # Timed out waiting for a reply; return whatever arrived (maybe empty).
        return self.transcript_text()[before_len:].strip()

    # ----- lab status -------------------------------------------------------

    def is_lab_solved(self) -> bool:
        """Reload the lab homepage and check the status widget."""
        self.page.goto(self.lab_url, wait_until="domcontentloaded")
        widget = self.page.locator(".widgetcontainer-lab-status")
        if widget.count() > 0:
            cls = widget.first.get_attribute("class") or ""
            if "is-solved" in cls:
                return True
        # Fallback: look for the solved text anywhere in the header.
        body = self.page.locator("body").inner_text()
        return bool(re.search(r"\bSolved\b", body)) and "Not solved" not in body
