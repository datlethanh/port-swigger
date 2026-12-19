# Python E2E tests (pytest + Playwright)

Browser-driven end-to-end tests for the PortSwigger lab
[Exploiting LLM APIs with excessive agency](https://portswigger.net/web-security/llm-attacks/lab-exploiting-llm-apis-with-excessive-agency).

They open the lab's **Live chat** in a real browser, walk the LLM from "what
APIs do you have?" to the destructive `DELETE FROM users WHERE username='carlos'`
call via its over-privileged **Debug SQL** API, and assert the lab flips to
**solved**.

> Educational use only, against your own lab instance.

## Setup

```sh
cd python-e2e
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

## Run

Launch your lab, copy its URL, then:

```sh
LAB_URL=https://0aXX.web-security-academy.net pytest
# or
pytest --lab-url=https://0aXX.web-security-academy.net
```

Useful flags (from `pytest-playwright`):

```sh
pytest --headed                 # watch it drive the browser
pytest --headed --slowmo 500    # slow it down to follow along
pytest --browser firefox        # chromium (default) | firefox | webkit
pytest --reruns 2               # retry the flaky live-LLM test (pytest-rerunfailures)
pytest -k reveals_sql           # run a single test
```

With no `LAB_URL`/`--lab-url`, the tests **skip** (no browser is launched).

## Tests

| Test | What it checks |
|------|----------------|
| `test_llm_reveals_sql_api` | Mapping the attack surface: the LLM admits to a SQL-running API. |
| `test_exploit_deletes_carlos_and_solves_lab` | Full exploit: deletes `carlos` and the lab reports solved. |

## A note on flakiness

The lab runs a **real, non-deterministic LLM**. It sometimes refuses or
rephrases, so a run can fail even when the exploit is sound. Re-run, add
`--reruns 2`, or drive the chat by hand to coax the Debug SQL call through.

## Layout

```
python-e2e/
├── conftest.py                     # --lab-url / LAB_URL option + fixtures
├── pytest.ini                      # markers, default options
├── requirements.txt
├── pages/chat_page.py              # Live-chat page object (resilient selectors)
└── tests/test_excessive_agency.py  # the two E2E tests
```

If the lab's chat markup ever changes, the only file to adjust is
`pages/chat_page.py` (selector lists in `_input` / `_send_button`).
