# PythonAnywhere Activator

Automatically logs into one or more **PythonAnywhere** accounts and extends
their web apps using Playwright and its bundled Chromium browser.

No Selenium server, ChromeDriver, or Docker is required. Each run processes the
configured accounts, prints a report, and can optionally send it through
[ntfy](https://ntfy.sh/).

------------------------------------------------------------------------

## 🔀 Available versions

This repository keeps both implementations on separate branches:

- `playwright-version` — the Playwright implementation described in this README.
- `main` — the Selenium implementation.

Switch branches with:

```bash
git switch main               # Selenium
git switch playwright-version # Playwright
```

------------------------------------------------------------------------

## ✨ Features

- Logs into multiple PythonAnywhere accounts
- Extends each account's web app
- Continues processing if one account fails
- Prints a success and failure report; optionally sends it via ntfy
- Runs Chromium headlessly on a server
- Starts with one command: `./run.sh`

------------------------------------------------------------------------

## 🧰 Requirements

- Linux
- Python 3.10 or newer
- Network access for the initial Playwright setup and PythonAnywhere
- Chromium system libraries (see [Troubleshooting](#-troubleshooting) if needed)

Playwright downloads and runs its own Chromium browser. You do not need to
install Google Chrome or ChromeDriver separately.

------------------------------------------------------------------------

## ⚙️ Configure

Copy the example environment file and add your account credentials:

```bash
cp .env.example .env
```

Set `ACCOUNTS` to a JSON array. Add an object for every account:

```dotenv
ACCOUNTS='[{"username":"user1","password":"pass1"},{"username":"user2","password":"pass2"}]'
DOMAIN=https://www.pythonanywhere.com
TOPIC=your-private-ntfy-topic
WAIT_TIMEOUT_MS=20000
HEADLESS=true
SLOW_MO_MS=0
```

`TOPIC` is optional. When empty, the report is printed locally and no ntfy
request is made. Keep `.env` private; it contains your account passwords.

------------------------------------------------------------------------

## ▶️ Run with one command

From the project directory, run:

```bash
./run.sh
```

On the first run, this command creates the `venv` environment, installs the
Python requirements and downloads Chromium, then runs the activator. Later
runs use the installed environment and only reinstall Python requirements if
`requirements.txt` changes.

------------------------------------------------------------------------

## 🖥️ Watch the browser while testing

To see Chromium's window, run the script directly on a computer with a desktop
session. Set these values in `.env` temporarily:

```dotenv
HEADLESS=false
SLOW_MO_MS=500
```

Then run `./run.sh`. Restore `HEADLESS=true` and `SLOW_MO_MS=0` for a headless
server run.

------------------------------------------------------------------------

## 📅 Schedule a monthly run

To run at 08:00 on the first day of every month, edit the paths below and add
the line with `crontab -e`:

```cron
0 8 1 * * cd /path/to/pythonanywhere-activator && ./run.sh >> /path/to/pythonanywhere-activator/activator.log 2>&1
```

You can also run it manually with one command:

```bash
cd /path/to/pythonanywhere-activator && ./run.sh
```

------------------------------------------------------------------------

## 📬 Report example

```text
PythonAnywhere Activator Report

⏰ 2026-02-12 08:00

Success: 1
Failed: 1

AccountOne ✅
AccountTwo ❌
```

------------------------------------------------------------------------

## 🛠️ Troubleshooting

If Chromium reports missing Linux libraries, install them once with:

```bash
sudo ./venv/bin/playwright install-deps chromium
```

Then run `./run.sh` again. Check the console output or `activator.log` for
account-specific login or extension errors.

------------------------------------------------------------------------

## 🔐 Security

- Store passwords only in `.env` or another protected environment source.
- Use a private, hard-to-guess ntfy topic.
- This project is not affiliated with PythonAnywhere.
