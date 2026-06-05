# 🔥 Burning Man 2026 — Team Checklist

## Local run
```bash
pip install flask
python app.py
# open http://localhost:5000
```

## Deploy to Railway (free, ~2 min)

1. Go to https://railway.app → sign up with GitHub
2. New Project → Deploy from GitHub repo
3. Push this folder to a GitHub repo, connect it
4. Railway auto-detects Procfile and deploys
5. Settings → Generate Domain → share the URL with your team

## Data files (auto-created in /data)
- `users.json` — registered names
- `votes.json` — all votes per item per user
- `log.txt` — full activity log with timestamps

## How it works
- Enter your name → that's your account (no password)
- Click Need ✓ or Skip ✗ on any item → saved to server instantly
- Every 8 seconds the app syncs all team votes
- You see colored chips showing who voted what on each item
- Log tab shows full history of all actions
