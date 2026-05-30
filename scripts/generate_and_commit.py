#!/usr/bin/env python3
"""
Daily Cybersecurity Content Generator
Generates content using Claude AI and commits to multiple GitHub repos.
"""

import os
import json
import requests
import base64
import anthropic
from datetime import datetime, timezone

# ─── CONFIG ───────────────────────────────────────────────────────────────────

GH_USERNAME = os.environ["GH_USERNAME"]
GH_PAT      = os.environ["GH_PAT"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]

TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")
DAY_OF_WEEK = datetime.now(timezone.utc).strftime("%A")

# Define your repos here — add/remove as needed
# Format: { "repo_name": "content_type" }
REPOS = {
    "tool-cheatsheets":    "tool_cheatsheet",
    "recon-tips":          "recon_tip",
    "cve-notes":           "cve_summary",
    "bugbounty-notes":     "bugbounty_writeup",
    "cybersec-facts":      "random_fact",
}

# ─── PROMPTS ──────────────────────────────────────────────────────────────────

PROMPTS = {
    "tool_cheatsheet": """You are a professional penetration tester. Generate a detailed cheatsheet entry for a specific hacking/recon/exploitation tool.
Pick a tool that hasn't been covered recently. Format as a clean Markdown file with:
- Tool name as H1 heading
- One-line description
- Installation command
- 5-10 practical usage examples with real flags and explanations
- Pro tips section
- Common use cases in bug bounty / pentest

Make it practical and useful for real engagements. Date: {date}""",

    "recon_tip": """You are an experienced bug bounty hunter. Write a detailed recon/enumeration tip or technique as a Markdown note.
Cover one specific technique in depth (e.g., subdomain enumeration, JS file analysis, VHOST discovery, Google dorks, etc.)
Include:
- Technique name as H1
- Why it matters
- Step-by-step methodology  
- Actual commands and tools used
- Real-world example scenario
- What to look for in output

Date: {date}""",

    "cve_summary": """You are a vulnerability researcher. Write a fictional but realistic CVE-style summary note for a hypothetical vulnerability in a common software.
Format as Markdown with:
- CVE ID (fictional, format: CVE-{year}-XXXXX)
- Affected software and version
- Vulnerability type (e.g., RCE, SSRF, SQLi, etc.)
- CVSS score and breakdown
- Technical description (2-3 paragraphs)
- Proof of concept concept (high level, no working exploit)
- Mitigation / patch advice
- References section

Make it educational and realistic. Date: {date}""",

    "bugbounty_writeup": """You are a bug bounty hunter writing notes for a future writeup. Generate a short bug bounty finding note/draft.
Include:
- Target type (e.g., "E-commerce platform", don't use real company names)
- Vulnerability found
- Steps to reproduce (numbered)
- Impact assessment
- CVSS / severity estimate
- Remediation suggestion
- Key lessons learned

Format as clean Markdown. Date: {date}""",

    "random_fact": """You are a cybersecurity educator. Write an interesting cybersecurity fact, concept, or piece of knowledge as a Markdown note.
It can be about:
- A historical hack or incident
- A cryptography concept
- A networking protocol vulnerability
- An OPSEC technique
- A social engineering tactic
- Malware history

Include depth — not just the fact but the WHY and HOW. Aim for 200-400 words. Date: {date}""",
}

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def generate_content(content_type: str) -> tuple[str, str]:
    """Call Claude API to generate content. Returns (filename, markdown_content)."""
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    
    prompt = PROMPTS[content_type].format(date=TODAY)
    
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}]
    )
    
    content = message.content[0].text
    
    # Generate a filename from the first H1 heading or fallback to date
    filename = f"{TODAY}.md"
    for line in content.split("\n"):
        if line.startswith("# "):
            title = line[2:].strip()
            slug = title.lower().replace(" ", "-").replace("/", "-")
            slug = "".join(c for c in slug if c.isalnum() or c == "-")[:50]
            filename = f"{TODAY}-{slug}.md"
            break
    
    return filename, content


def get_or_init_repo(repo_name: str) -> bool:
    """Create repo if it doesn't exist. Returns True if ready."""
    url = f"https://api.github.com/repos/{GH_USERNAME}/{repo_name}"
    headers = {
        "Authorization": f"token {GH_PAT}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    r = requests.get(url, headers=headers)
    if r.status_code == 200:
        return True
    
    # Create the repo
    create_url = "https://api.github.com/user/repos"
    payload = {
        "name": repo_name,
        "description": f"🔐 Auto-generated daily cybersecurity notes | {repo_name.replace('-', ' ').title()}",
        "private": False,
        "auto_init": True,
    }
    r = requests.post(create_url, headers=headers, json=payload)
    if r.status_code == 201:
        print(f"  ✅ Created repo: {repo_name}")
        return True
    else:
        print(f"  ❌ Failed to create repo {repo_name}: {r.text}")
        return False


def commit_file(repo_name: str, filename: str, content: str) -> bool:
    """Commit a file to the repo via GitHub API."""
    headers = {
        "Authorization": f"token {GH_PAT}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    # File goes into a folder named by year/month
    year_month = datetime.now(timezone.utc).strftime("%Y/%m")
    filepath = f"{year_month}/{filename}"
    url = f"https://api.github.com/repos/{GH_USERNAME}/{repo_name}/contents/{filepath}"
    
    encoded = base64.b64encode(content.encode("utf-8")).decode("utf-8")
    
    # Check if file already exists (get its SHA)
    sha = None
    r = requests.get(url, headers=headers)
    if r.status_code == 200:
        sha = r.json().get("sha")
    
    payload = {
        "message": f"📝 Daily update: {TODAY} - {filename.replace('.md', '').replace(TODAY + '-', '')}",
        "content": encoded,
        "committer": {
            "name": "CyberBot 🤖",
            "email": "cyberbot@users.noreply.github.com"
        }
    }
    if sha:
        payload["sha"] = sha
    
    r = requests.put(url, headers=headers, json=payload)
    if r.status_code in (200, 201):
        print(f"  ✅ Committed {filepath} to {repo_name}")
        return True
    else:
        print(f"  ❌ Failed to commit to {repo_name}: {r.status_code} {r.text[:200]}")
        return False


def update_readme(repo_name: str, content_type: str, latest_filename: str):
    """Update README.md with a summary table of recent commits."""
    headers = {
        "Authorization": f"token {GH_PAT}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    readme_url = f"https://api.github.com/repos/{GH_USERNAME}/{repo_name}/contents/README.md"
    
    readme_content = f"""# 🔐 {repo_name.replace('-', ' ').title()}

> Auto-generated daily cybersecurity content by CyberBot 🤖  
> Last updated: **{TODAY}**

## What's in here?

Daily notes on `{content_type.replace('_', ' ')}` topics — generated and committed automatically every day.

## Latest entry
[{latest_filename}](./{datetime.now(timezone.utc).strftime('%Y/%m')}/{latest_filename})

## Structure
```
YYYY/
  MM/
    YYYY-MM-DD-topic-name.md
```

---
*Maintained by an automated pipeline. Content is AI-generated for educational purposes.*
"""
    
    encoded = base64.b64encode(readme_content.encode("utf-8")).decode("utf-8")
    
    sha = None
    r = requests.get(readme_url, headers=headers)
    if r.status_code == 200:
        sha = r.json().get("sha")
    
    payload = {
        "message": f"📚 Update README - {TODAY}",
        "content": encoded,
        "committer": {
            "name": "CyberBot 🤖",
            "email": "cyberbot@users.noreply.github.com"
        }
    }
    if sha:
        payload["sha"] = sha
    
    requests.put(readme_url, headers=headers, json=payload)


# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    print(f"\n🔐 Daily Cybersecurity Content Bot")
    print(f"📅 Date: {TODAY} ({DAY_OF_WEEK})")
    print(f"👤 GitHub User: {GH_USERNAME}")
    print(f"📦 Target repos: {len(REPOS)}\n")
    
    success_count = 0
    
    for repo_name, content_type in REPOS.items():
        print(f"\n🗂️  Processing: {repo_name} [{content_type}]")
        
        # Ensure repo exists
        if not get_or_init_repo(repo_name):
            continue
        
        # Generate content via Claude
        print(f"  🤖 Generating {content_type} content...")
        try:
            filename, content = generate_content(content_type)
            print(f"  📄 Generated: {filename} ({len(content)} chars)")
        except Exception as e:
            print(f"  ❌ Generation failed: {e}")
            continue
        
        # Commit to repo
        if commit_file(repo_name, filename, content):
            update_readme(repo_name, content_type, filename)
            success_count += 1
    
    print(f"\n✅ Done! {success_count}/{len(REPOS)} repos updated successfully.")
    print(f"🟩 Your GitHub graph just got greener!\n")


if __name__ == "__main__":
    main()
