# 🟩 GitHub Green Bot — Daily Cybersecurity Content Automator

Automatically generates and commits cybersecurity content to multiple GitHub repos every day using Claude AI + GitHub Actions.

**No VPS needed. No Kali running 24/7. Just set it up once and forget it.**

---

## 📦 Repos that get auto-populated

| Repo | Content Type |
|------|-------------|
| `tool-cheatsheets` | Hacking tool cheatsheets (nmap, ffuf, burp, etc.) |
| `recon-tips` | Recon & enumeration techniques |
| `cve-notes` | CVE-style vulnerability summaries |
| `bugbounty-notes` | Bug bounty finding writeup drafts |
| `cybersec-facts` | Interesting cybersecurity facts & concepts |

---

## 🚀 Setup (One-time, ~5 minutes)

### Step 1 — Create this automation repo on GitHub

```bash
# On your Kali machine:
mkdir github-green && cd github-green
git init
git remote add origin https://github.com/YOUR_USERNAME/github-green.git
```

Copy all files from this folder into it, then push:

```bash
git add .
git commit -m "🤖 Initial bot setup"
git push -u origin main
```

---

### Step 2 — Get a GitHub Personal Access Token (PAT)

1. Go to → **GitHub → Settings → Developer Settings → Personal Access Tokens → Tokens (classic)**
2. Click **Generate new token (classic)**
3. Set expiration: **No expiration** (or 1 year)
4. Select scopes:
   - ✅ `repo` (full repo access)
   - ✅ `workflow`
5. Copy the token — you won't see it again!

---

### Step 3 — Get an Anthropic API Key

1. Go to → **https://console.anthropic.com/settings/keys**
2. Create a new API key
3. Copy it

> 💡 Cost estimate: ~$0.01–0.03 per day (5 content pieces × Claude Sonnet)

---

### Step 4 — Add secrets to your GitHub repo

Go to your `github-green` repo → **Settings → Secrets and variables → Actions → New repository secret**

Add these 3 secrets:

| Secret Name | Value |
|------------|-------|
| `GH_PAT` | Your GitHub Personal Access Token |
| `ANTHROPIC_API_KEY` | Your Anthropic API key |
| `GH_USERNAME` | Your GitHub username (e.g. `durgesh123`) |

---

### Step 5 — Enable Actions

Go to your repo → **Actions tab** → Click **"I understand my workflows, enable them"**

---

## ✅ That's it!

The bot will now run every day at **9:00 AM IST** automatically.

- It creates the target repos if they don't exist
- Generates fresh content using Claude AI
- Commits with dated filenames into `YYYY/MM/` folders
- Updates each repo's README

---

## 🔧 Customization

**Change schedule** — Edit `.github/workflows/daily-commit.yml`:
```yaml
- cron: '30 3 * * *'   # 9 AM IST = 3:30 AM UTC
```
Use https://crontab.guru to calculate your preferred time in UTC.

**Add/remove repos** — Edit `scripts/generate_and_commit.py`:
```python
REPOS = {
    "tool-cheatsheets":  "tool_cheatsheet",
    "my-new-repo":       "recon_tip",       # add new
    # "cve-notes":       "cve_summary",     # comment out to disable
}
```

**Manual trigger** — Go to Actions tab → Select workflow → Click **"Run workflow"**

---

## 🧪 Test locally (optional)

```bash
export GH_PAT="your_token"
export ANTHROPIC_API_KEY="your_key"
export GH_USERNAME="your_username"

pip install anthropic requests
python scripts/generate_and_commit.py
```

---

## 💡 Tips

- Make the `github-green` automation repo **private** so your API keys setup stays clean
- The 5 content repos can be **public** — good for your profile
- Add a pinned repo note like *"Daily cybersecurity notes, auto-generated"*
