"""Shared pytest fixtures/options for the lab E2E tests.

The lab instance URL is unique per launch, so it is supplied at run time via
either the ``--lab-url`` command-line option or the ``LAB_URL`` environment
variable, e.g.::

    LAB_URL=https://0aXX.web-security-academy.net pytest
    pytest --lab-url=https://0aXX.web-security-academy.net
"""

import os

import pytest


def pytest_addoption(parser):
    parser.addoption(
        "--lab-url",
        action="store",
        default=None,
        help="Base URL of the PortSwigger lab instance "
        "(e.g. https://0aXX.web-security-academy.net). "
        "Falls back to the LAB_URL environment variable.",
    )


@pytest.fixture(scope="session")
def lab_url(request) -> str:
    url = request.config.getoption("--lab-url") or os.environ.get("LAB_URL")
    if not url:
        pytest.skip(
            "No lab URL provided. Pass --lab-url=<https://...> or set LAB_URL. "
            "Each PortSwigger lab instance has a unique URL."
        )
    return url.rstrip("/")


@pytest.fixture
def chat(lab_url, page):
    """A ready-to-use ChatPage pointed at the lab's Live chat.

    ``lab_url`` is requested before ``page`` so that a missing URL skips the
    test before Playwright bothers launching a browser.
    """
    from pages.chat_page import ChatPage

    cp = ChatPage(page, lab_url)
    cp.open()
    return cp
