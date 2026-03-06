# Getting Started Guide

## Prerequisites

- Python 3.10+
- A free Groq account → [console.groq.com](https://console.groq.com)
- A Telegram account (for bot deployment)

---

## Step 1: Clone & Install

```bash
git clone https://github.com/yourusername/BasicTrainingAI.git
cd BasicTrainingAI
pip install -r requirements.txt
```

---

## Step 2: Get Your Free API Keys

### Groq API (LLM — required)
1. Go to [console.groq.com](https://console.groq.com)
2. Sign up for free (no credit card needed)
3. Click "API Keys" → "Create API Key"
4. Copy your key (starts with `gsk_`)

**Free quota**: 6,000 requests/day, 500,000 tokens/minute — more than enough!

### Telegram Bot Token (for deployment)
1. Open Telegram, search for `@BotFather`
2. Send `/newbot`
3. Choose a name (e.g., "My Store Bot")
4. Choose a username (must end in `bot`, e.g., `mystorebot`)
5. Copy the token provided

---

## Step 3: Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your keys:
```env
GROQ_API_KEY=gsk_your_key_here
TELEGRAM_BOT_TOKEN=1234567890:your_token_here
BOT_NAME=Aria
BUSINESS_NAME=My Store
```

---

## Step 4: Test with Notebooks (Google Colab)

Run the notebooks in order:
1. `notebooks/00_setup.ipynb` — Install & test API
2. `notebooks/01_first_chatbot.ipynb` — Simple chatbot
3. `notebooks/02_memory_chatbot.ipynb` — Add memory
4. `notebooks/03_react_agent.ipynb` — Add tools (ReAct)
5. `notebooks/04_knowledge_base_rag.ipynb` — Add FAQ/SOP
6. `notebooks/05_complete_agent.ipynb` — Full agent demo

**To open in Colab:**
1. Go to [colab.research.google.com](https://colab.research.google.com)
2. File → Open → GitHub
3. Enter your repo URL
4. Select any notebook

---

## Step 5: Customize for Your Client

### Edit Product Catalog
```python
# templates/ecommerce_chatbot_template.py
CATALOG = {
    "hoodie": {
        "name": "Premium Hoodie",
        "price": 199_000,
        "stock": 20,
        "description": "..."
    },
    # Add your products here!
}
```

### Edit FAQ/Knowledge Base
```python
KNOWLEDGE_BASE = [
    "Your return policy is...",
    "Business hours are...",
    # Add more FAQ here!
]
```

### Edit Bot Personality
```env
# In .env
BOT_NAME=Asha
BOT_PERSONA=You are Asha, a warm and helpful assistant for...
BUSINESS_NAME=Fashion Hub
```

---

## Step 6: Run Telegram Bot

```bash
# Development (polling mode)
python src/channels/telegram_bot.py

# Or use the template
python templates/ecommerce_chatbot_template.py
```

Your bot is now live on Telegram! Test it by sending a message.

---

## Step 7: Deploy to Production

### Option A: Railway.app (Recommended — Free tier)
1. Push code to GitHub
2. Go to [railway.app](https://railway.app)
3. New Project → Deploy from GitHub repo
4. Add environment variables (GROQ_API_KEY, TELEGRAM_BOT_TOKEN, etc.)
5. Railway auto-deploys on every push!

### Option B: Render.com (Free tier)
1. Push code to GitHub
2. Go to [render.com](https://render.com)
3. New → Web Service → Connect GitHub repo
4. Build command: `pip install -r requirements.txt`
5. Start command: `python src/channels/telegram_bot.py`
6. Add environment variables in dashboard

### Option C: Google Colab (Testing only)
Run the bot cell in notebook — it runs as long as Colab is open.
Not suitable for production (sleeps after inactivity).

---

## Troubleshooting

### "GROQ_API_KEY not found"
- Make sure `.env` file exists and has the key
- Run: `export GROQ_API_KEY=your_key` to set it manually

### "Bot doesn't respond"
- Check Telegram token is correct
- Make sure bot isn't already running elsewhere (only one polling instance)

### "ChromaDB error"
- Install: `pip install chromadb`
- Clear old DB: `rm -rf data/chroma_db`

### Bot is slow
- Switch to `llama-3.1-8b-instant` model for faster responses
- Reduce `max_iterations` in agent config

---

## Free Tier Limits

| Service | Free Limit |
|---------|-----------|
| Groq API | 6,000 req/day |
| Railway.app | $5 credit/month (≈500 hrs) |
| Render.com | 750 hrs/month |
| ChromaDB | Unlimited (local) |
| HuggingFace | Unlimited (local) |

For most small business clients, free tiers are sufficient!

---

*INSAN-AI Community | Module 11 | Aji Teguh, M.Sc*
