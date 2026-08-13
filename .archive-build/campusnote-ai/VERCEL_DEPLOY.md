# CampusNote AI — Vercel College Demo Deployment

## What changed

- `demo/knowledge_base.json`: 6 demo subjects and 48 RAG passages.
- `api/index.py`: lightweight FastAPI serverless RAG endpoint.
- `requirements.txt`: minimal Vercel Python dependencies, separate from the original backend requirements.
- `frontend/src/services/api.js`: same-origin `/api` requests.
- `frontend/src/context/AuthContext.jsx`: demo mode bypasses login.
- `vercel.json`: builds the Vite frontend and routes the SPA.

## 1. Put the project on GitHub

From the project root:

```powershell
git init
git add .
git commit -m "Prepare CampusNote AI Vercel demo"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/campusnote-ai.git
git push -u origin main
```

## 2. Import into Vercel

1. Open Vercel and choose **Add New Project**.
2. Import the GitHub repository.
3. Keep the root directory as the repository root.
4. The project already contains `vercel.json`; do not set a separate backend root.
5. Deploy.

The repo uses a Vite React build plus a Python FastAPI function under `api/index.py`, a pattern supported by Vercel's current Python runtime.

## 3. Add the AI key

In **Vercel → Project → Settings → Environment Variables**, add:

```text
LLM_API_KEY=your_anthropic_api_key
LLM_MODEL=claude-sonnet-4-6
LLM_MAX_TOKENS=900
VITE_DEMO_MODE=true
```

Use your actual available Anthropic model name if `claude-sonnet-4-6` is not enabled for your account. The demo also works without the key by using the retrieved passage directly, but the final answer will then be extractive rather than LLM-generated.

After changing environment variables, redeploy the project so the new values are used.

## 4. Test the backend

Open:

```text
https://YOUR-PROJECT.vercel.app/api/health
```

You should see `knowledge_entries: 48` and `subjects: 6`.

## 5. Test the chatbot

Open the home page, click **Launch College Demo**, choose a subject and unit, then try:

- `Explain normalization and 2NF with example.`
- `What is a decision tree?`
- `Explain Dijkstra algorithm.`
- `Compare FIFO and LRU page replacement.`
- `What is the difference between classification and regression?`

The response contains a **Sources** section showing the retrieved demo note, unit, page, and excerpt.

## 6. What to say during the college demo

Use this flow:

1. Select **Database Management Systems → Unit 2**.
2. Ask **Explain normalization and 2NF with example.**
3. Explain that the question first goes through the **retrieval layer**.
4. The retriever ranks the bundled knowledge passages and selects the most relevant chunks.
5. Those chunks are inserted into the **grounded prompt**.
6. The LLM generates the answer only from the retrieved notes.
7. The UI displays the source passage, proving where the answer came from.

## 7. Important project limitation

The 48 passages are **demo knowledge**, not official faculty notes. Replace or extend `demo/knowledge_base.json` with your actual LMS/Campus Stack notes before presenting it as an official college-notes system.

For a later production version with continuous document upload, move the knowledge store to a managed database/vector store rather than relying on serverless local storage.
