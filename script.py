import json
import logging
import os
from datetime import datetime

import requests
from dotenv import load_dotenv
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

DOMAIN = os.getenv("DOMAIN", "https://www.pythonanywhere.com").rstrip("/")
TOPIC = os.getenv("TOPIC", "").strip()
WAIT_TIMEOUT_MS = int(os.getenv("WAIT_TIMEOUT_MS", "20000"))
HEADLESS = os.getenv("HEADLESS", "true").strip().lower() not in {"0", "false", "no"}
SLOW_MO_MS = int(os.getenv("SLOW_MO_MS", "0"))


def load_accounts() -> list[dict[str, str]]:
    try:
        accounts = json.loads(os.getenv("ACCOUNTS", "[]"))
    except json.JSONDecodeError as error:
        raise ValueError("ACCOUNTS must contain a valid JSON array") from error

    if not isinstance(accounts, list):
        raise ValueError("ACCOUNTS must be a JSON array")

    for index, account in enumerate(accounts, start=1):
        if not isinstance(account, dict) or not account.get("username") or not account.get("password"):
            raise ValueError(f"Account #{index} must include username and password")
    return accounts


def login(page, username: str, password: str) -> None:
    page.goto(f"{DOMAIN}/login/", wait_until="domcontentloaded")
    page.locator("#id_auth-username").fill(username)
    page.locator("#id_auth-password").fill(password)
    page.locator("#id_auth-password").press("Enter")
    # Accessing the account page below also confirms that authentication worked.
    page.wait_for_load_state("domcontentloaded")


def extend_webapp(page, username: str) -> None:
    page.goto(f"{DOMAIN}/user/{username}/webapps", wait_until="domcontentloaded")
    page.locator(".webapp_extend").click(timeout=WAIT_TIMEOUT_MS)


def logout(page) -> None:
    button = page.locator(".logout_link")
    if button.count():
        button.first.click(timeout=WAIT_TIMEOUT_MS)


def build_report(results: list[tuple[str, bool]]) -> str:
    if not results:
        return "PythonAnywhere Activator ⚠️\nNo accounts were processed."

    results = sorted(results, key=lambda result: result[0].lower())
    success_count = sum(success for _, success in results)
    lines = [f"{username} {'✅' if success else '❌'}" for username, success in results]
    now = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    summary = f"Success: {success_count}\nFailed: {len(results) - success_count}\n\n"
    return f"PythonAnywhere Activator Report\n\n⏰ {now}\n\n{summary}" + "\n".join(lines)


def send_report(results: list[tuple[str, bool]]) -> None:
    if not TOPIC:
        logging.info("TOPIC is empty; skipping ntfy report")
        return

    try:
        response = requests.post(
            f"https://ntfy.sh/{TOPIC}", data=build_report(results).encode("utf-8"), timeout=10
        )
        response.raise_for_status()
        logging.info("Report sent successfully")
    except requests.RequestException as error:
        logging.error("Could not send ntfy report: %s", error)


def process_account(browser, account: dict[str, str]) -> tuple[str, bool]:
    username = account["username"]
    context = None

    try:
        context = browser.new_context()
        page = context.new_page()
        page.set_default_timeout(WAIT_TIMEOUT_MS)
        login(page, username, account["password"])
        extend_webapp(page, username)
        page.wait_for_timeout(2000)
        try:
            logout(page)
        except PlaywrightTimeoutError:
            logging.warning("Logout did not complete for %s", username)
        logging.info("Extended web app for %s", username)
        return username, True
    except Exception:
        logging.exception("Failed to process %s", username)
        return username, False
    finally:
        if context is not None:
            context.close()


def main() -> None:
    accounts = load_accounts()
    results: list[tuple[str, bool]] = []

    if accounts:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=HEADLESS, slow_mo=SLOW_MO_MS)
            try:
                for account in accounts:
                    results.append(process_account(browser, account))
            finally:
                browser.close()

    report = build_report(results)
    print(report)
    send_report(results)


if __name__ == "__main__":
    main()
