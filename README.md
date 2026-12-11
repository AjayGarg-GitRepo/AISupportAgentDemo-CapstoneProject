# Render deployment: AI Support Resolution Agent (demo)

This is a **standalone Render-adapted demonstration service**, not an exact feature-for-feature export of the final Jupyter notebook. It retains synthetic authorized order/ticket lookup, LangGraph, SQLite checkpoints, HITL, feedback, live Pinecone retrieval and a reviewer-only Gemini quotation endpoint. **The Phase 7 routing proposal/review/activation/rollback APIs and document ingestion are not included in this web-service adaptation.** Do not present it as a full production migration.

## Deploy via GitHub and Render

1. Extract this ZIP. Put the **contents of this folder** at the GitHub repository root and push to a private repo.
2. In Render, create a Python Web Service from that repo (or use `render.yaml`).
3. Build: `pip install -r requirements.txt`.
4. Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`.
5. Set two **different, long random** secrets in Render: `DEMO_API_TOKEN` and `REVIEW_TOKEN`.
6. Initially leave `LIVE_RAG=false`, `LIVE_GEMINI=false`, `ENABLE_LIVE_DRAFT_EVALUATION=false`.
7. Check `/health` and `/docs`, then POST `/support` with `x-demo-token`.
8. To enable live retrieval, configure `GOOGLE_API_KEY`, `PINECONE_API_KEY`, index, namespace, tenant and embedding model/dimension, then set `LIVE_RAG=true`.
9. To test reviewer-only Gemini generation, set `LIVE_GEMINI=true`, `ENABLE_LIVE_DRAFT_EVALUATION=true`; use `/evaluation/live-draft` with `x-reviewer-token`. **Never treat drafts as approved customer responses.**
10. Optional LangSmith: set `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY` and `LANGSMITH_PROJECT`.

### Sample requests

POST `/support` header `x-demo-token`:
`{"thread_id":"demo-order-001","user_id":"alice","query":"Where is ORD-100?"}`

POST `/support` to initiate approval:
`{"thread_id":"demo-hitl-001","user_id":"alice","query":"My account was hacked"}`

POST `/approve` header `x-reviewer-token`:
`{"thread_id":"demo-hitl-001","user_id":"alice","approved":true}`

POST `/evaluation/live-draft` header `x-reviewer-token`:
`{"query":"How can I dispute an invoice?"}`

## Critical limitations

- Render Free web services lose **local SQLite state on spin-down, restart and redeploy**. For durable memory use paid persistent storage or an external database.
- Demo shared tokens and caller-provided user IDs are not real authentication.
- The web service runs a single process; it is not designed for horizontal scaling.
- Live RAG answers remain review-only, regardless of Gemini availability.
- Never put secrets in GitHub; use Render environment settings.
- Use synthetic records and knowledge only.
