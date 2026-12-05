# Telegram Bot (Python)

## 1. Token lein
Telegram me **@BotFather** -> `/newbot` -> token copy karein.

## 2. Local run
```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # token aur ADMIN_IDS bharein
python main.py
```

## 3. Free hosting (Render - webhook mode)
1. Code GitHub par push karein (`.env` push NA karein).
2. render.com -> New -> **Web Service** -> repo select.
3. Build: `pip install -r requirements.txt` | Start: `python main.py`
4. Environment variables: `BOT_TOKEN`, `ADMIN_IDS`, `WEBHOOK_SECRET`,
   `WEBHOOK_URL` = aapki Render URL (jaise `https://mybot.onrender.com`).
5. Free plan par service idle hone par so jati hai; pehla message thoda late aa sakta hai.
   Webhook mode me Telegram message aate hi service ko jaga deta hai.

## Structure
- `main.py` - entry point
- `bot/config.py` - settings
- `bot/handlers.py` - commands/logic
