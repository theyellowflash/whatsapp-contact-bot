# WhatsApp Contact Bot

A Python and Selenium script that sends a personalised WhatsApp message to each contact in a CSV file through WhatsApp Web.

## Features

- Reads contacts with pandas and greets each person by name
- Messages only people marked `yes` in the `OptIn` column
- Previews every message by default; nothing is sent without `--send`
- Reports who could not be reached

## Setup

Needs Python 3.12+ and Google Chrome. Selenium downloads the matching driver by itself.

```
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Copy `sample_contacts.csv` to `contacts.csv` and add your contacts. Each person must also be saved in your phone's contacts.

## Usage

```
python whatsapp_bot.py contacts.csv "class starts at 9am tomorrow"          # preview
python whatsapp_bot.py contacts.csv "class starts at 9am tomorrow" --send   # send
```

## Tests

```
python -m unittest discover tests
```

## Limitations and responsible use

- WhatsApp Web's class names change often, so the selectors at the top of the script may need updating.
- WhatsApp's terms restrict automated and bulk messaging, and accounts can be banned. This is a learning project; for real use, choose the official WhatsApp Business Platform.
- Only message people who agreed to hear from you.
