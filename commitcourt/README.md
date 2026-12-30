# CommitCourt

**CommitCourt** is a multi-agent AI code review courtroom built by **Yash Shukla**.
Three specialized judges (**Security**, **Performance**, and **UX**) review commits, surface actionable findings, compute a Trust Score, and generate a patched diff.

## Features
- **Emerald Studio** minimalist dark UI (`index.html`)
- **Hybrid Engine:** Runs with live **Flask + Gemini AI** backend when deployed, or seamlessly falls back to the built-in static heuristic engine (ideal for GitHub Pages)
- 4 built-in buggy commit scenarios + custom code paste & file upload
- Playback controls (`1x`, `2x`, `Instant`, Pause/Resume, Replay)
- **Unified** & **Side-by-Side** Diff Viewer
- One-click **Apply Patch to Editor**, **Copy Patched Code**, **Export `.md`**, and **Print / PDF**

## Run Locally in VS Code
```bash
pip install -r requirements.txt
# Optional: copy .env.example to .env and add GEMINI_API_KEY
python app.py
```
Open `http://localhost:5000` in your browser.

## Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit: CommitCourt by Yash Shukla"
git branch -M main
git remote add origin https://github.com/yash130608/CommitCourt.git
git push -u origin main
```

## Author
- **Yash Shukla**
- GitHub: [github.com/yash130608](https://github.com/yash130608)
- LinkedIn: [linkedin.com/in/yash-shukla-24907b368](https://www.linkedin.com/in/yash-shukla-24907b368/)
