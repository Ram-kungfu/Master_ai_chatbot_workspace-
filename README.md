# Master_ai_chatbot_workspace-
Koi bhi chat bot banao. All in one in any subject 

# 🤖 Master AI Workspace v2.0

दुनिया का कोई भी chatbot बनाने वाला production tool — CLI, Web UI, Telegram, WhatsApp, REST API, Vector Memory (RAG), Docker.

## 🎯 Features

| Feature | Status |
|---|---|
| Any domain bot (E-comm, Agri, Medical, Code, Travel…) | ✅ |
| 6 AI providers (OpenRouter, Gemini, OpenAI, Claude, Groq, Ollama) | ✅ |
| Auto System Prompt (Bot Architect) | ✅ |
| Per-bot chat history (JSON, trimmed) | ✅ |
| Vector memory — RAG (ChromaDB + MiniLM) | ✅ |
| Rate limiting | ✅ |
| API key auth (REST) | ✅ |
| CLI, Streamlit, Telegram, WhatsApp | ✅ |
| Retry + rate-limit backoff | ✅ |
| Config backups + migrations | ✅ |
| Docker + Compose | ✅ |
| Tests (pytest) | ✅ |

## 🚀 Quick Start

```bash
git clone <your-repo> master_ai_workspace
cd master_ai_workspace
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env         # keys भरें
python scripts/seed_bots.py  # demo bots (optional)
python -m src.main           # CLI
