# Deploy the COVID Insight dashboard

Two free hosting options. **Hugging Face Spaces is the recommended path** — direct git push, no GitHub middle step, generous free quota, native Streamlit support.

The repo is already deploy-ready:

- **Data is parquet, 77 MB total** (5× smaller than the original CSVs). Largest file `data/compact.parquet` is 28.6 MB — well under any free-tier limit.
- **Loaders prefer parquet, fall back to CSV.** `src/covid_viz_project.py::load_csv()` and `src/dashboard_app.py::load_policy_data()` both check `data/<name>.parquet` first.
- **`requirements.txt`** pins the runtime deps.
- **`README.md`** has Hugging Face Space frontmatter — no extra config file needed.
- **`.gitignore`** excludes the raw CSVs (363 MB) and other large dev artifacts so they never get pushed.

---

## Option A — Hugging Face Spaces (recommended)

### One-time setup

1. Sign in at **<https://huggingface.co/join>** (free).
2. Create an access token: **Settings → Access Tokens → New token → Write scope**. Copy it.
3. Install the CLI:
   ```bash
   pip install -U huggingface_hub
   huggingface-cli login   # paste the token
   ```

### Deploy (3 commands)

From the project root:

```bash
# 1. Initialize git if not already a repo
git init
git add .
git commit -m "Initial deploy of COVID Insight dashboard"

# 2. Create the Space (replace <your-username>)
huggingface-cli repo create covid-insight --type space --space_sdk streamlit

# 3. Push
git remote add space https://huggingface.co/spaces/<your-username>/covid-insight
git push space main
```

The Space builds automatically from `requirements.txt` and starts `src/dashboard_app.py` (because of the `app_file:` line in the README frontmatter). First boot takes 2–4 minutes; subsequent reloads are seconds. Public URL:

> `https://huggingface.co/spaces/<your-username>/covid-insight`

### When you change code

```bash
git add -u && git commit -m "Update X" && git push space main
```

The Space rebuilds and redeploys automatically.

### Quotas (free tier)

- 16 GB persistent storage
- 2 vCPU + 16 GB RAM (CPU Basic, free)
- Sleeps after 48 h of inactivity, wakes on next visit
- Public Spaces are unmetered

---

## Option B — Streamlit Community Cloud

Same artifacts, different push step. Requires the repo to be on GitHub.

1. Push to GitHub:
   ```bash
   git init
   git add .
   git commit -m "Initial deploy"
   gh repo create covid-insight --public --source=. --push   # needs `gh` CLI
   ```
2. Go to **<https://share.streamlit.io>** → sign in with GitHub.
3. **New app** → pick the repo → **Main file path:** `src/dashboard_app.py` → Deploy.
4. Public URL: `https://<your-username>-covid-insight-...streamlit.app`

### Quotas (free tier)

- 1 GB resource limit per app
- Sleeps after 7 days of inactivity
- Public apps are unmetered

---

## Common pitfalls

- **`git push` rejects a >100 MB file.** Means a CSV slipped through the gitignore. Fix: `git rm --cached <file>`, ensure it's in `.gitignore`, recommit. The deploy uses parquet under `data/`; raw CSVs at project root are explicitly ignored.
- **App boots but charts are empty.** Confirm `data/*.parquet` files were committed (`git ls-files data/`). Without them the loaders fall through to CSV which won't be in the deploy.
- **`pyarrow` import error.** Already in `requirements.txt`. If you're testing locally first: `pip install pyarrow`.
- **Cold-start latency.** The first request loads 77 MB of parquet into memory. Streamlit caches it for subsequent users. Don't worry about the first 5–10 s.

---

## Re-generating the parquet files

If the upstream CSVs change, regenerate:

```bash
python3 scripts/convert_csvs_to_parquet.py
```

This rewrites every `data/<name>.parquet` from the corresponding `<name>.csv` at project root.

---

## Local development

The dashboard still runs locally, against either parquet (preferred) or the raw CSVs (fallback):

```bash
pip install -r requirements.txt
streamlit run src/dashboard_app.py
```

Open <http://localhost:8501>.
