# Daily Email Sender - Idioms, Words & Quotes

A Python script that sends one **Idiom** with meaning and usage, one **Word** with meaning and usage, and one **Quote** over Gmail SMTP.

It uses only the Python 3 standard library, reads from local JSON files, and saves sent IDs in `data/sent_history.json` so items do not repeat until a full cycle is done.

## Data Included

- `data/idioms.json` - 671 idioms
- `data/words.json` - 1,000 words
- `data/quotes.json` - 728 quotes

## Project Structure

```text
DailyEmailSender-IdiomsQuotesWords/
├── main.py                      # Main runner: calls helpers, sends email, updates history
├── test.py                      # Sends a random [TEST] email without updating history
├── config.py                    # Reads SMTP settings from .env
├── helpers/
│   ├── storage_helper.py        # Loads JSON, picks unseen items, saves sent_history.json
│   ├── idiom_helper.py          # Idiom picker and formatter
│   ├── word_helper.py           # Word picker and formatter
│   ├── quote_helper.py          # Quote picker and formatter
│   └── email_helper.py          # Builds HTML/plain-text email and sends via Gmail SMTP
├── data/
│   ├── idioms.json
│   ├── words.json
│   ├── quotes.json
│   └── sent_history.json        # Created automatically after first successful send
├── scripts/
│   └── validate_data.py         # Checks for duplicates and missing fields
├── .env.example
└── README.md
```

## Setup

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Fill in your Gmail address and 16-character Gmail App Password in `.env`:
   ```env
   GMAIL_SENDER_EMAIL=yourname@gmail.com
   GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
   RECIPIENT_EMAIL=yourname@gmail.com
   SENDER_NAME=Daily Dose
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=465
   ```

## Usage

Preview the email in the terminal without sending or updating history:
```bash
python3 main.py --dry-run
```

Save an HTML preview file to view in a browser:
```bash
python3 main.py --dry-run --preview-html preview.html
```

Send a random `[TEST]` email without updating `sent_history.json`:
```bash
python3 test.py
```

Send the real daily email and record sent IDs in `sent_history.json`:
```bash
python3 main.py
```

Validate data files after adding new entries:
```bash
python3 scripts/validate_data.py
python3 scripts/validate_data.py --fix
```

On Windows, replace `python3` with `py`.

## Adding a New Section

1. Create a JSON file in `data/` where each item has a unique `id`.
2. Add a helper in `helpers/` following `helpers/idiom_helper.py` with a `build_*_section(history)` function.
3. Add that function to `CONTENT_BUILDERS` in `main.py`.

## Future Ideas

Ideas I can add later:

- **Phrasal Verbs:** Daily phrasal verb with meaning and usage.
- **Commonly Confused Words:** Pairs like *affect vs. effect* or *discreet vs. discrete*.
- **Mental Models:** One thinking concept a day like *Pareto Principle* or *Sunk Cost Fallacy*.
- **Fun Facts:** One short fact to use in conversations.
- **Conversation Starters:** One question or icebreaker.
- **Book Takeaways:** One short lesson from a book.
- **Weekly Recap Email:** Sunday summary of the past 7 idioms and words.
- **Day Counter:** Show the day number in the header from `sent_history.json`.
- **Multiple Recipients:** Support comma-separated emails in `RECIPIENT_EMAIL`.
- **Telegram or Discord Delivery:** Send the same daily note to chat apps.
- **SMTP Retry:** Retry automatically on temporary network errors.
- **Live API or AI Source:** Fetch fresh items from an API or LLM with JSON files as fallback.
