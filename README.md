# Daily Email Sender - Idioms, Words & Quotes

A simple Python script that sends me one **Idiom** with its meaning and usage, one **Word** with its meaning and usage, and one **Quote** every morning at 8:00 AM via Gmail SMTP.

Built using a helper pattern so the code stays clean, runs easily on a VPS cron job, and makes it straightforward to add more daily sections later.

---

## Features

- **Zero external dependencies:** Uses only the Python 3 standard library.
- **No repeats:** Tracks sent IDs in `data/sent_history.json` so nothing repeats until the full list is finished, then resets automatically.
- **Safe history updates:** History is saved only after Gmail SMTP confirms the email went through.
- **Curated JSON datasets included:**
    - `data/idioms.json`: 671 unique idioms with meanings and usage examples
    - `data/words.json`: 1,000 unique words with parts of speech, meanings, and usage examples
    - `data/quotes.json`: 728 unique quotes across philosophy, humor, science, literature, and everyday life
- **Clean email format:** Sends a readable HTML email along with a plain-text fallback.
- **Modular helper pattern:** Each section lives in its own file inside `helpers/`.

---

## Project Structure

```text
DailyEmailSender-IdiomsQuotesWords/
├── main.py                      # Calls helpers, builds email, sends it, updates history
├── test.py                      # Sends a random [TEST] email without updating history
├── config.py                    # Loads Gmail SMTP settings from .env
├── helpers/
│   ├── __init__.py
│   ├── storage_helper.py        # JSON loader, non-repeating picker, and history saver
│   ├── idiom_helper.py          # Picks and formats the daily idiom
│   ├── word_helper.py           # Picks and formats the daily word
│   ├── quote_helper.py          # Picks and formats the daily quote
│   └── email_helper.py          # Builds HTML/text email and sends via Gmail SMTP
├── data/
│   ├── idioms.json              # 671 unique idioms
│   ├── words.json               # 1,000 unique words
│   ├── quotes.json              # 728 unique quotes
│   └── sent_history.json        # Auto-created after the first successful run
├── scripts/
│   └── validate_data.py         # Checks for duplicates and schema issues
├── .env.example                 # Template for Gmail SMTP config
├── .gitignore
└── README.md
```

---

## Setup

### 1. Configure `.env`

Copy `.env.example` to `.env` and fill in your Gmail address and 16-character Gmail App Password:

```bash
cp .env.example .env
```

```env
GMAIL_SENDER_EMAIL=yourname@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
RECIPIENT_EMAIL=yourname@gmail.com
SENDER_NAME=Daily Dose
SMTP_HOST=smtp.gmail.com
SMTP_PORT=465
```

To generate a Gmail App Password, enable 2-Step Verification in your Google Account and create one under **Security -> 2-Step Verification -> App passwords**. Keep `.env` out of Git.

### 2. Test with Dry Run

Preview the generated email in the terminal without sending anything or modifying `sent_history.json`:

```bash
python3 main.py --dry-run
```

Save an HTML preview file to check the layout in a browser:

```bash
python3 main.py --dry-run --preview-html preview.html
```

### 3. Send a Test Email

Send a random `[TEST]` email to check Gmail delivery without touching `sent_history.json`:

```bash
python3 test.py
```

### 4. Run the Daily Script

Send today's email and record the sent IDs in `sent_history.json`:

```bash
python3 main.py
```

On Windows with the Python launcher:

```powershell
py main.py --dry-run
py test.py
py main.py
```

---

## VPS Cron Job Setup (8:00 AM Daily)

1. Put the project folder on the VPS, for example `/home/ubuntu/DailyEmailSender-IdiomsQuotesWords`.
2. Create `.env` on the VPS and restrict its permissions:
   ```bash
   chmod 600 /home/ubuntu/DailyEmailSender-IdiomsQuotesWords/.env
   ```
3. Check the VPS timezone so 8:00 AM matches local time:
   ```bash
   timedatectl
   # sudo timedatectl set-timezone Asia/Kathmandu
   ```
4. Open crontab:
   ```bash
   crontab -e
   ```
5. Add the daily 8:00 AM job:
   ```cron
   0 8 * * * /usr/bin/python3 /home/ubuntu/DailyEmailSender-IdiomsQuotesWords/main.py >> /home/ubuntu/DailyEmailSender-IdiomsQuotesWords/cron.log 2>&1
   ```
   Run `which python3` on the VPS to double-check the Python binary path.

---

## Validating Data Files

After adding new entries to `data/idioms.json`, `data/words.json`, or `data/quotes.json`, check for duplicates or missing fields:

```bash
python3 scripts/validate_data.py
```

To automatically remove duplicates, renumber IDs, and update `total_count`:

```bash
python3 scripts/validate_data.py --fix
```

---

## Adding a New Section Later

1. Add a new JSON file inside `data/`, with a unique `id` on each item.
2. Create a helper file inside `helpers/` modeled on `helpers/idiom_helper.py` that returns a section dict from a `build_*_section(history)` function.
3. Register that builder in `CONTENT_BUILDERS` inside `main.py`:
   ```python
   CONTENT_BUILDERS = [
       build_idiom_section,
       build_word_section,
       build_quote_section,
       build_phrasal_verb_section,
   ]
   ```

---

## Future Ideas

Ideas I can add later:

### More Daily Sections
- **Phrasal Verbs:** Everyday expressions like *brush up on*, *follow through*, *iron out* with meaning and usage.
- **Commonly Confused Words:** Quick comparisons like *affect vs. effect* or *discreet vs. discrete*.
- **Mental Models:** One practical thinking concept a day like *Pareto Principle*, *Sunk Cost Fallacy*, or *Hanlon's Razor*.
- **Fun Facts:** One short interesting fact to bring up in conversations.
- **Conversation Starters:** One good question or icebreaker for casual chats.
- **Book Takeaways:** One short lesson from a book.

### Extra Features
- **Weekly Recap Email:** A Sunday email summarizing the past 7 idioms and words for revision.
- **Day Counter:** Show the current day number in the header using `sent_history.json`.
- **Multiple Recipients:** Allow comma-separated emails in `RECIPIENT_EMAIL`.
- **Telegram or Discord Delivery:** Add another delivery helper to send the same daily note on chat apps.
- **SMTP Retry:** Retry automatically if the VPS has a brief network drop at 8:00 AM.
- **Live API or AI Fallback:** Fetch fresh items from an API or LLM later while keeping the JSON files as backup.
