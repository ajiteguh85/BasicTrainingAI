# API Reference

## Core Modules

---

### `src.core.llm`

#### `get_llm(model, temperature, max_tokens, streaming)`
Get a configured Groq LLM instance.

```python
from src.core.llm import get_llm, get_smart_llm, get_fast_llm

# Default (best free model)
llm = get_llm()

# Fastest model
llm = get_fast_llm()

# Most capable model
llm = get_smart_llm()

# Custom config
llm = get_llm(
    model="llama-3.3-70b-versatile",
    temperature=0.7,
    max_tokens=1024
)
```

**Available Free Models:**
| Model ID | Speed | Quality | Context |
|----------|-------|---------|---------|
| `llama-3.3-70b-versatile` | Medium | ⭐⭐⭐⭐⭐ | 128k |
| `llama-3.1-8b-instant` | Fast | ⭐⭐⭐ | 128k |
| `mixtral-8x7b-32768` | Medium | ⭐⭐⭐⭐ | 32k |
| `gemma2-9b-it` | Fast | ⭐⭐⭐ | 8k |

---

### `src.core.memory`

#### `get_session_history(session_id)`
Get or create chat history for a user.

```python
from src.core.memory import get_session_history, clear_session

# Get history for user
history = get_session_history("user_telegram_12345")

# Add messages
history.add_user_message("Hello!")
history.add_ai_message("Hi there!")

# Clear memory
clear_session("user_telegram_12345")

# Get all sessions
sessions = get_all_sessions()  # {session_id: message_count}
```

---

### `src.core.tools`

Available tools that the agent can use:

```python
from src.core.tools import (
    check_stock,
    get_product_info,
    calculate_price,
    get_business_hours,
    check_order_status,
    get_store_promotions,
    ALL_TOOLS,
)

# Use individual tools directly
result = check_stock.invoke("hoodie")
# Returns: "✅ Premium Hoodie is AVAILABLE — 20 pcs in stock. Price: Rp 199,000"

result = calculate_price.invoke({"product_name": "hoodie", "quantity": 2, "promo_code": "WELCOME10"})
# Returns formatted price breakdown
```

---

### `src.core.agent`

#### `create_agent(tools, bot_name, business_name, persona, verbose)`
Create a ReAct AI agent.

```python
from src.core.agent import create_agent, run_agent

# Basic agent
agent = create_agent()

# Custom agent
agent = create_agent(
    tools=ALL_TOOLS,
    bot_name="Asha",
    business_name="Fashion House",
    persona="You are Asha, a stylish and helpful fashion advisor...",
    verbose=True,  # Show reasoning steps
)

# Run the agent
response = run_agent(agent, "Is the hoodie in stock?", chat_history=[])
print(response)
```

---

### `src.knowledge_base.rag_chain`

#### `KnowledgeBase`

```python
from src.knowledge_base import KnowledgeBase, create_knowledge_base

# Auto-load from data directory
kb = create_knowledge_base()

# Or manual setup
kb = KnowledgeBase(persist_directory="./my_kb")

# Add documents
kb.add_texts([
    "Our hoodie comes in 5 sizes.",
    "Return policy: 7 days.",
])

# Load from file
kb.load_from_file("./data/my_sop.txt")
kb.load_from_json("./data/my_faq.json")

# Query
answer = kb.query("What is your return policy?")
print(answer)

# Get document count
print(f"KB has {kb.document_count()} documents")
```

---

### `src.channels.telegram_bot`

#### `TelegramBot`

```python
from src.channels.telegram_bot import TelegramBot

# Initialize and run
bot = TelegramBot(token="your_telegram_token")
bot.run()  # Polling mode (development)

# Webhook mode (production)
bot.run(webhook_url="https://your-domain.railway.app")
```

**Bot Commands:**
| Command | Description |
|---------|-------------|
| `/start` | Welcome message and feature overview |
| `/help` | Show available commands |
| `/clear` | Reset conversation memory |
| `/status` | Bot statistics (all users) |
| `/feedback` | Rate the conversation |

---

### `src.features.analytics`

```python
from src.features.analytics import AnalyticsTracker

tracker = AnalyticsTracker()

# Log events
tracker.log_event(user_id, "start")
tracker.log_message(user_id, "Hello!", direction="in")

# Get reports
summary = tracker.get_summary()
# {total_messages: 150, unique_users: 32, messages_today: 12, avg_rating: "4.2/5"}

popular = tracker.get_popular_questions(top_n=5)
daily = tracker.get_daily_stats(days=7)

# Print dashboard
tracker.print_dashboard()
```

---

### `src.features.escalation`

```python
from src.features.escalation import EscalationManager

escalation = EscalationManager()

# Check if message should escalate to human
should = escalation.should_escalate("I want a refund, this is a scam!")
# Returns: True

message = escalation.get_escalation_message()
# Returns: "Connecting you with a human agent..."
```

---

### `src.features.multilingual`

```python
from src.features.multilingual import LanguageDetector

detector = LanguageDetector()

# Detect language
lang = detector.detect("Berapa harga hoodie?")  # Returns: "id"
lang = detector.detect("How much is the hoodie?")  # Returns: "en"

# Get language instruction for system prompt
instruction = detector.get_language_instruction("id")
# Returns: "IMPORTANT: The customer is writing in Indonesian..."

# Get greeting in detected language
greeting = detector.get_greeting("id")  # Returns: "Halo! Saya siap membantu Anda. 😊"
```

---

## Configuration Reference

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GROQ_API_KEY` | ✅ | — | Groq API key (gsk_...) |
| `TELEGRAM_BOT_TOKEN` | ✅ | — | Telegram bot token |
| `GROQ_MODEL` | ❌ | `llama-3.3-70b-versatile` | LLM model name |
| `BOT_NAME` | ❌ | `Aria` | Bot's display name |
| `BOT_PERSONA` | ❌ | Default | Bot personality prompt |
| `CHROMA_DB_PATH` | ❌ | `./data/chroma_db` | Vector DB storage |
| `EMBEDDING_MODEL` | ❌ | `all-MiniLM-L6-v2` | HuggingFace model |
| `ESCALATION_THRESHOLD` | ❌ | `0.4` | Confidence threshold |
| `TELEGRAM_ADMIN_ID` | ❌ | — | Admin Telegram user ID |
| `GOOGLE_CREDENTIALS_PATH` | ❌ | — | Google Sheets creds |
| `CRM_SHEET_ID` | ❌ | — | Google Sheet ID for CRM |

---

*INSAN-AI Community | Module 11 | Aji Teguh, M.Sc*
