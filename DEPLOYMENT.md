# DEPLOYMENT.md

Deployment guide for the Multi-Document RAG Copilot.

This project runs locally. It has no cloud backend. Deployment here means two things: running it on a machine, and shipping the code to GitHub with a Pages site.

## 1. Prerequisites

- Python 3.11 or newer installed.
- Git and a GitHub account. GitHub user: harshvardhankulkarni.
- An OpenAI API key. Optional: a Cohere API key for reranking.

## 2. Local Run

```bash
git clone <repo-url>
cd Multi-Document-RAG-Copilot
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

Create the data folders and the `.env` file, then run.

```bash
mkdir -p data/documents data/vectorstore data/eval
streamlit run frontend/streamlit_app.py
```

Installation and setup details: `docs/GETTING-STARTED.md`.

## 3. .env Setup

Create `.env` at the project root. Never commit it. A copy of the keys lives in `.env.example` with empty values, and that file is committed.

```
OPENAI_API_KEY=sk-your-key-here
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
VECTOR_STORE=./data/vectorstore
CHUNK_SIZE=800
CHUNK_OVERLAP=100
RETRIEVAL_K=4
TOP_K_RERANK=4
```

Optional for reranking:

```
CO_API_KEY=your-cohere-key
```

Full reference: `docs/CONFIGURATION.md`.

## 4. GitHub Push

Make sure `.env`, `data/documents`, and `data/vectorstore` are ignored. Check `.gitignore` before adding files.

From the project root:

```bash
git init
git add .
git commit -m "feat: Multi-Document RAG Copilot"
git branch -M main
git remote add origin https://github.com/harshvardhankulkarni/Multi-Document-RAG-Copilot.git
git push -u origin main
```

After a change, add, commit, and push again:

```bash
git add .
git commit -m "feat: describe the change"
git push
```

## 5. Enable GitHub Pages

1. On GitHub, open the `Multi-Document-RAG-Copilot` repo.
2. Go to Settings.
3. In the Pages section, set Source to Deploy from a branch.
4. Choose the `main` branch and the root folder.
5. Save. Pages builds the site in a minute or two.

The site lives at:

https://harshvardhankulkarni.github.io/Multi-Document-RAG-Copilot/

The Pages site presents the docs and the architecture page. The Streamlit app itself runs locally, not in Pages.

## 6. Re-deploy Flow

After local changes pass the checks in `TEST_PLAN.md`:

1. Update the docs if the behavior changed.
2. Commit and push to `main`.
3. Verify the Pages site reflects the latest docs.
4. Run the eval script one more time and update the score table in the README if needed.

## 7. Security Notes

- `.env` stays out of the repo. Add it to `.gitignore`.
- Data folders stay out of the repo. Add them to `.gitignore`.
- If a key leaks, revoke it in the OpenAI platform and generate a new one.
- Do not paste real secrets into the README or the Pages site.