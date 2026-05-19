# Telegram Job Vacancy Parser

Parser for Telegram channels that finds job vacancy posts, stores processed messages in a local SQLite database, and sends matched vacancies to a Telegram chat through a bot.

## Features

- Parses configured Telegram channels with Pyrogram.
- Detects relevant IT vacancies by keywords and score.
- Saves processed messages to avoid duplicate notifications.
- Sends vacancy notifications through Telegram Bot API.
- Supports custom channel lists through environment variables.

## Requirements

- Python 3.10+
- Telegram API credentials from https://my.telegram.org
- Telegram bot token from BotFather
- A Telegram chat ID for notifications

## Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

On Linux or macOS, activate the virtual environment with:

```bash
source venv/bin/activate
```

## Configuration

Create a local `.env` file from the example:

```bash
copy .env.example .env
```

On Linux or macOS:

```bash
cp .env.example .env
```

Fill in the required values:

```env
TELEGRAM_APP_ID=your_telegram_app_id
TELEGRAM_API_HASH=your_telegram_api_hash
BOT_TOKEN=your_bot_token
NOTIFY_CHAT_ID=your_notify_chat_id
```

Optional custom channels:

```env
CHANNELS=channel1,channel2,channel3
```

If `CHANNELS` is not set, the parser uses the default list from `channels.py`.

## Usage

Run the parser:

```bash
python main.py
```

On Windows, you can also run:

```bat
start.bat
```

On the first run, Pyrogram may ask for your Telegram phone number and confirmation code. This creates local session files. These files are private and must not be committed.

## Local Files

The app creates local runtime files:

- `vacancies.db` - SQLite database with processed messages and matched vacancies.
- `vacancy_parser.session` - local Telegram authorization session.
- `vacancy_parser.session-journal` - SQLite journal for the session.

These files are ignored by `.gitignore` and should stay only on your machine.

## Security

Never commit real secrets or local runtime data:

- `.env`
- `*.session`
- `*.db`
- `venv/`
- `__pycache__/`

Only `.env.example` should be committed.

If a token was accidentally exposed, rotate it immediately in BotFather or the relevant provider dashboard.

## Project Structure

- `main.py` - application entry point.
- `config.py` - environment-based configuration.
- `parser.py` - Telegram channel parsing logic.
- `matcher.py` - vacancy matching and salary extraction.
- `database.py` - SQLite storage helpers.
- `notifier.py` - Telegram bot notifications.
- `channels.py` - default channel list.

