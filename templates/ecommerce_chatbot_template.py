"""
E-Commerce AI Agent Chatbot Template
=====================================
Ready-to-use template for online store clients.

HOW TO USE:
1. Edit the BUSINESS CONFIG section below
2. Add your product catalog to CATALOG dict
3. Add your FAQ to KNOWLEDGE_BASE list
4. Set your Groq API key and Telegram token in .env
5. Run: python templates/ecommerce_chatbot_template.py

SELLABLE PRICE: Rp 500,000 - 1,500,000 setup fee
              + Rp 200,000 - 500,000/month maintenance
"""

import os
import json
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_community.chat_message_histories import ChatMessageHistory
from collections import defaultdict

load_dotenv()

# ╔══════════════════════════════════════════════════════════════╗
# ║               BUSINESS CONFIG — EDIT THIS!                  ║
# ╚══════════════════════════════════════════════════════════════╝

BUSINESS_CONFIG = {
    "store_name": "My Online Store",           # ← Change this
    "bot_name": "Aria",                         # ← Change this
    "currency": "IDR",
    "free_shipping_threshold": 300_000,         # ← Change this (IDR)
    "shipping_fee": 15_000,
    "instagram": "@mystore",                    # ← Change this
    "whatsapp": "+62-xxx-xxxx-xxxx",           # ← Change this
    "email": "support@mystore.com",            # ← Change this
    "business_hours": "Mon-Sat 09:00-21:00 WIB, Sunday 10:00-18:00 WIB",
}

# ╔══════════════════════════════════════════════════════════════╗
# ║               PRODUCT CATALOG — EDIT THIS!                  ║
# ╚══════════════════════════════════════════════════════════════╝

CATALOG = {
    # "keyword": {"name": "Display Name", "price": 100000, "stock": 50, "description": "..."}
    "hoodie": {
        "name": "Premium Hoodie",
        "price": 199_000,
        "stock": 20,
        "description": "High-quality cotton hoodie. Available in S, M, L, XL, XXL. Colors: Black, Navy, Grey.",
    },
    "tshirt": {
        "name": "Classic T-Shirt",
        "price": 89_000,
        "stock": 50,
        "description": "100% combed cotton. Sizes S-XXXL. Colors: White, Black, Grey, Navy, Red.",
    },
    "kaos": {  # Indonesian keyword alias
        "name": "Classic T-Shirt",
        "price": 89_000,
        "stock": 50,
        "description": "100% combed cotton. Sizes S-XXXL. Colors: White, Black, Grey, Navy, Red.",
    },
}

PROMO_CODES = {
    "WELCOME10": 10,  # 10% discount
    "VIP20": 20,       # 20% discount
}

# ╔══════════════════════════════════════════════════════════════╗
# ║            KNOWLEDGE BASE (FAQ) — EDIT THIS!                ║
# ╚══════════════════════════════════════════════════════════════╝

KNOWLEDGE_BASE = [
    f"Store name is {BUSINESS_CONFIG['store_name']}. We sell quality apparel online.",
    f"Business hours: {BUSINESS_CONFIG['business_hours']}.",
    f"Free shipping for orders above Rp {BUSINESS_CONFIG['free_shipping_threshold']:,}.",
    "Return policy: 7 days, unused items, original packaging required.",
    "Payment methods: Bank transfer (BCA, Mandiri, BRI, BNI), GoPay, OVO, Dana, ShopeePay, COD.",
    "Delivery time: Jakarta 1-2 days, Java 2-3 days, outside Java 3-5 days.",
    # Add more FAQ here!
]

# ══════════════════════════════════════════════════════════════


def _setup_llm():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("Set GROQ_API_KEY in your .env file")
    return ChatGroq(api_key=api_key, model="llama-3.3-70b-versatile", temperature=0.6)


def _setup_knowledge_base():
    """Initialize RAG knowledge base if chromadb is available."""
    try:
        from langchain_huggingface import HuggingFaceEmbeddings
        from langchain_community.vectorstores import Chroma
        from langchain.chains import RetrievalQA

        embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2", model_kwargs={"device": "cpu"}
        )
        vectorstore = Chroma.from_texts(KNOWLEDGE_BASE, embeddings)
        llm = _setup_llm()
        return RetrievalQA.from_chain_type(
            llm=llm, chain_type="stuff",
            retriever=vectorstore.as_retriever(search_kwargs={"k": 2})
        )
    except ImportError:
        return None


# ── Tools ────────────────────────────────────────────────────────────────

@tool
def check_product(product_name: str) -> str:
    """Check if a product is available and its price. Use for stock/availability questions."""
    p = CATALOG.get(product_name.lower())
    if not p:
        available = ", ".join(set(v["name"] for v in CATALOG.values()))
        return f"Product '{product_name}' not found. We sell: {available}"
    if p["stock"] == 0:
        return f"{p['name']}: Currently OUT OF STOCK. Please check back later."
    return f"{p['name']}: {p['stock']} pcs available | Price: Rp {p['price']:,} | {p['description']}"


@tool
def get_order_total(product_name: str, quantity: int, promo_code: str = "") -> str:
    """Calculate the total price for an order, including shipping and any discounts."""
    p = CATALOG.get(product_name.lower())
    if not p:
        return f"Product '{product_name}' not found."
    subtotal = p["price"] * quantity
    discount_pct = PROMO_CODES.get(promo_code.upper(), 0)
    discount = int(subtotal * discount_pct / 100)
    after_discount = subtotal - discount
    shipping = 0 if after_discount >= BUSINESS_CONFIG["free_shipping_threshold"] else BUSINESS_CONFIG["shipping_fee"]
    total = after_discount + shipping

    result = [f"🧾 Order Summary:", f"   {p['name']} × {quantity} = Rp {subtotal:,}"]
    if discount > 0:
        result.append(f"   Promo ({promo_code}): -Rp {discount:,}")
    result.append(f"   Shipping: {'FREE ✨' if shipping == 0 else f'Rp {shipping:,}'}")
    result.append(f"   **TOTAL: Rp {total:,}**")
    return "\n".join(result)


@tool
def get_store_info() -> str:
    """Get current store status, hours, and contact information."""
    cfg = BUSINESS_CONFIG
    now = datetime.now()
    is_open = 9 <= now.hour < 21
    return (
        f"🏪 {cfg['store_name']}\n"
        f"⏰ Hours: {cfg['business_hours']}\n"
        f"🟢 Status: {'OPEN' if is_open else 'CLOSED'} ({now.strftime('%H:%M')} WIB)\n"
        f"📱 WA: {cfg['whatsapp']}\n"
        f"📸 IG: {cfg['instagram']}\n"
        f"📧 Email: {cfg['email']}"
    )


@tool
def answer_faq(question: str) -> str:
    """Search FAQ and knowledge base to answer product/policy/shipping questions."""
    # Simple keyword matching fallback (use RAG chain in production)
    q_lower = question.lower()
    for doc in KNOWLEDGE_BASE:
        # Check if any word from question appears in doc
        words = [w for w in q_lower.split() if len(w) > 3]
        if any(w in doc.lower() for w in words):
            return doc
    return "I don't have specific information about that. Please contact our support team directly."


# ── Agent ────────────────────────────────────────────────────────────────

TOOLS = [check_product, get_order_total, get_store_info, answer_faq]

AGENT_PROMPT = PromptTemplate(
    template="""You are {bot_name}, a professional and friendly AI customer service agent for {store_name}.

Your goal: Help customers find products, check prices, and answer questions. Be concise and helpful.
Always respond in the SAME LANGUAGE as the customer (auto-detect: Indonesian or English).

Tools:
{tools}

Format (follow exactly):
Question: customer's message
Thought: what do I need to do?
Action: tool_name [{tool_names}]
Action Input: input for the tool
Observation: tool result
Thought: I now have the answer
Final Answer: your response to the customer

Conversation history:
{chat_history}

Question: {input}
Thought: {agent_scratchpad}""",
    input_variables=["input", "chat_history", "agent_scratchpad"],
    partial_variables={
        "bot_name": BUSINESS_CONFIG["bot_name"],
        "store_name": BUSINESS_CONFIG["store_name"],
        "tools": "\n".join(f"- {t.name}: {t.description}" for t in TOOLS),
        "tool_names": ", ".join(t.name for t in TOOLS),
    },
)


class EcommerceAgent:
    """Ready-to-sell e-commerce AI agent."""

    def __init__(self):
        llm = _setup_llm()
        agent = create_react_agent(llm, TOOLS, AGENT_PROMPT)
        self.executor = AgentExecutor(
            agent=agent, tools=TOOLS,
            verbose=False, max_iterations=5,
            handle_parsing_errors=True
        )
        self.user_memories: dict = defaultdict(ChatMessageHistory)
        self.escalation_words = [
            "refund", "broken", "scam", "fraud", "angry", "complaint",
            "human agent", "real person", "cs manusia", "minta refund"
        ]

    def chat(self, user_id: str, message: str) -> str:
        """Process a customer message and return a response."""
        # Check escalation
        if any(w in message.lower() for w in self.escalation_words):
            return (
                f"I understand your concern. I'm connecting you with our team. 🙏\n"
                f"Please contact us directly:\n"
                f"📱 WhatsApp: {BUSINESS_CONFIG['whatsapp']}\n"
                f"📧 Email: {BUSINESS_CONFIG['email']}"
            )

        memory = self.user_memories[user_id]
        try:
            result = self.executor.invoke({
                "input": message,
                "chat_history": memory.messages[-10:],
            })
            response = result.get("output", "Sorry, I couldn't process that. Please try again.")
        except Exception as e:
            response = "I'm having a small issue. Please try again or contact support."

        memory.add_user_message(message)
        memory.add_ai_message(response)
        return response


# ── CLI Demo ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(f"\n{'=' * 55}")
    print(f"  🤖 {BUSINESS_CONFIG['bot_name']} — {BUSINESS_CONFIG['store_name']}")
    print(f"  Powered by Llama 3.3 70B (Groq) | FREE")
    print(f"{'=' * 55}")
    print("  Type 'quit' to exit\n")

    agent = EcommerceAgent()
    demo_user = "cli_user_001"

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit"):
            print(f"{BUSINESS_CONFIG['bot_name']}: Thank you! Have a great day! 👋")
            break
        response = agent.chat(demo_user, user_input)
        print(f"{BUSINESS_CONFIG['bot_name']}: {response}\n")
