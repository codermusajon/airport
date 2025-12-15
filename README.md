# Airport bot

Simple Telegram bot (Aiogram) for managing flights and photo approvals.

How to run locally

1. Create a virtual environment and install deps:

```bash
python -m venv .venv
source .venv/bin/activate   # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. Configure your `BOT_TOKEN` in `bot.py` or use an env var.

3. Run the bot:

```bash
python bot.py
```

Initialize git and push to GitHub

1. Create a repository on GitHub (via website).
2. Add the remote and push:

```bash
git remote add origin https://github.com/<your-username>/<repo>.git
git branch -M main
git push -u origin main
```

If you want the SQLite DB included in the repo, remove the `airport.db` ignore line from `.gitignore`.
