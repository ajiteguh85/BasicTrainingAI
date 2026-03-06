# 🤖 BasicTrainingAI — Learn & Sell AI Agent Chatbots

**From Zero to Monetization in 30 Days | 100% Free Tech Stack**

> Based on Module 11, INSAN-AI Community — by Aji Teguh, M.Sc

---

## 📌 What You'll Build

A production-ready **AI Agent Chatbot** using the best free LLMs, deployable to Telegram and WhatsApp — packaged as a sellable service for SMBs (UMKM).

```
User Message → AI Agent (LLM + Memory + Tools + Knowledge Base) → Smart Reply
```

---

## 🧰 Tech Stack (100% FREE)

| Layer       | Technology                          | Notes                      |
|-------------|-------------------------------------|----------------------------|
| 🧠 LLM      | **Groq API** → Llama 3.3 70B        | 6,000 req/day free         |
| 🔗 Framework| **LangChain** 0.3+                  | Agent + Memory + Tools     |
| 💾 Memory   | **ChromaDB** / FAISS                | Local vector database      |
| 📐 Embedding| **HuggingFace** all-MiniLM-L6-v2   | Free, no API key needed    |
| 📱 Channel  | **Telegram Bot API**                | Unlimited, free            |
| ☁️ Deploy   | **Railway.app** / **Render.com**    | Free tier available        |
| 🖥️ IDE      | **Google Colab**                    | Free cloud GPU/CPU         |

---

## 📁 Repository Structure

```
BasicTrainingAI/
├── 📓 notebooks/              # Step-by-step Google Colab notebooks
│   ├── 00_setup.ipynb
│   ├── 01_first_chatbot.ipynb
│   ├── 02_memory_chatbot.ipynb
│   ├── 03_react_agent.ipynb
│   ├── 04_knowledge_base_rag.ipynb
│   └── 05_complete_agent.ipynb
│
├── 🐍 src/                    # Production source code
│   ├── core/                  # LLM, memory, tools, agent
│   ├── knowledge_base/        # RAG pipeline
│   ├── channels/              # Telegram & WhatsApp bots
│   └── features/              # Paid add-on features
│
├── 📊 data/                   # Sample FAQ, catalog, SOP
├── 🚀 deploy/                 # Docker, Railway, Render configs
├── 📋 templates/              # Business chatbot templates
└── 📚 docs/                   # Guides and API reference
```

---

## 🗺️ Learning Roadmap (30 Days)

### Phase 0: Setup (Day 1)
- [ ] Create Groq account → get free API key at [console.groq.com](https://console.groq.com)
- [ ] Create Telegram bot → chat `@BotFather` → `/newbot`
- [ ] Install dependencies: `pip install -r requirements.txt`

### Phase 1: Concepts (Day 2-3)
- Chatbot vs AI Agent differences
- 4 core components: LLM, Memory, Tools, Planning
- Open notebook `01_first_chatbot.ipynb`

### Phase 2: ReAct Framework (Day 4-5)
- Reasoning + Acting loop
- Thought → Action → Observation → Answer
- Open notebook `03_react_agent.ipynb`

### Phase 3: Hands-On Coding (Day 6-12)
| Step | Topic                | Notebook               |
|------|----------------------|------------------------|
| 1    | Setup Groq API       | `00_setup.ipynb`       |
| 2    | First Chatbot        | `01_first_chatbot.ipynb`|
| 3    | Add Memory           | `02_memory_chatbot.ipynb`|
| 4    | Add Tools (ReAct)    | `03_react_agent.ipynb` |
| 5    | Knowledge Base (RAG) | `04_knowledge_base_rag.ipynb`|

### Phase 4: Deploy (Day 13-18)
- Deploy Telegram bot to Railway.app
- Optional: WhatsApp via Baileys or WhatsApp Business API

### Phase 5: Feature Upgrades (Day 19-25)
| Feature           | Add-on Price  |
|-------------------|---------------|
| Multi-language    | +Rp 300k      |
| Analytics Dashboard| +Rp 500k     |
| Order Tracking    | +Rp 500k      |
| Auto-Escalation   | +Rp 300k      |
| CRM (Google Sheet)| +Rp 500k      |
| Feedback System   | +Rp 300k      |

### Phase 6: Monetization (Day 26-30)
- Setup fee: Rp 500k – 2M per client
- Monthly maintenance: Rp 200k – 500k/month
- Target: SMBs (online shops, F&B, services, property)

---

## 🚀 Quick Start

### 1. Clone & Install
```bash
git clone https://github.com/yourusername/BasicTrainingAI.git
cd BasicTrainingAI
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env with your keys
```

### 3. Run Telegram Bot
```bash
python src/channels/telegram_bot.py
```

### 4. Or Open Colab Notebooks
Upload any `notebooks/*.ipynb` to [colab.research.google.com](https://colab.research.google.com)

---

## 💰 Income Projection

| Level              | Clients | Monthly Income  |
|--------------------|---------|-----------------|
| Beginner (part-time)| 2      | Rp 2.1M/month   |
| Active (side hustle)| 5      | Rp 5.5M/month   |
| Serious (full-time) | 10     | Rp 14M+/month   |

> 🔑 **Key**: Monthly maintenance = recurring passive income
> 10 clients × Rp 300k = Rp 3M/month passive

---

## 🎯 Target Markets

- 🛒 **Online Shops** → 24/7 CS, stock check, promotions
- 🍔 **F&B / Restaurants** → Menu, reservations, orders via Telegram/WA
- 💼 **Service Businesses** → FAQ bot for consultants, clinics, etc.
- 🏠 **Property** → Listing info, auto-schedule viewings

---

## 📚 Documentation

- [Getting Started Guide](docs/GETTING_STARTED.md)
- [Monetization Guide](docs/MONETIZATION_GUIDE.md)
- [API Reference](docs/API_REFERENCE.md)

---

## 📜 License

MIT License — free to use, modify, and sell your implementations.

---

*INSAN-AI Community | International Madani Association | Module 11*
*Aji Teguh, M.Sc*
