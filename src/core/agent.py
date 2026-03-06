"""
AI Agent Builder — Combines LLM + Memory + Tools + Knowledge Base.

Uses LangChain's ReAct (Reasoning + Acting) framework.
The agent thinks, picks tools, observes results, and provides answers.

Architecture:
  User Message
       ↓
  [Agent Executor]
       ↓
  [LLM: Llama 3.3 70B via Groq]  ←→  [Tools: check_stock, etc.]
       ↓                              [Knowledge Base: ChromaDB]
  [Memory: ConversationBuffer]
       ↓
  Final Response
"""

import os
from typing import List, Optional
from dotenv import load_dotenv

from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import BaseTool

from .llm import get_llm
from .tools import ALL_TOOLS

load_dotenv()


# ── System Prompt for the Agent ────────────────────────────────────────────
REACT_SYSTEM_PROMPT = """You are {bot_name}, a smart and helpful AI assistant for {business_name}.

{persona}

You have access to the following tools:
{tools}

Use the following format STRICTLY:

Question: the input question you must answer
Thought: think about what to do, do you need a tool?
Action: the action to take, must be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (repeat Thought/Action/Observation as needed)
Thought: I now know the final answer
Final Answer: the final answer to the customer's question

Important guidelines:
- ALWAYS be polite, professional, and helpful
- If you don't know something, say so honestly and suggest alternatives
- Keep responses concise but complete
- Use emojis sparingly to be friendly
- Respond in the SAME LANGUAGE the customer uses
- If the question is unrelated to business, politely redirect
- For complaints, show empathy first, then solve the problem

Previous conversation:
{chat_history}

Question: {input}
Thought: {agent_scratchpad}"""


def create_agent(
    tools: Optional[List[BaseTool]] = None,
    bot_name: str = None,
    business_name: str = None,
    persona: str = None,
    verbose: bool = False,
    max_iterations: int = 5,
) -> AgentExecutor:
    """
    Create a fully configured ReAct AI Agent.

    Args:
        tools: List of LangChain tools. Defaults to ALL_TOOLS.
        bot_name: Agent's name (from env BOT_NAME or 'Aria').
        business_name: Your business name.
        persona: Custom personality prompt.
        verbose: Show reasoning steps (good for debugging).
        max_iterations: Max tool-use cycles before giving up.

    Returns:
        AgentExecutor: Ready-to-use agent.

    Example:
        >>> agent = create_agent(verbose=True)
        >>> result = agent.invoke({
        ...     "input": "Is the hoodie in stock?",
        ...     "chat_history": []
        ... })
        >>> print(result["output"])
    """
    llm = get_llm()
    agent_tools = tools or ALL_TOOLS

    resolved_bot_name = bot_name or os.getenv("BOT_NAME", "Aria")
    resolved_business = business_name or os.getenv("BUSINESS_NAME", "Our Store")
    resolved_persona = persona or os.getenv(
        "BOT_PERSONA",
        "You are a professional and friendly customer service assistant."
    )

    prompt = PromptTemplate(
        template=REACT_SYSTEM_PROMPT,
        input_variables=["input", "chat_history", "agent_scratchpad"],
        partial_variables={
            "tools": "\n".join(f"- {t.name}: {t.description}" for t in agent_tools),
            "tool_names": ", ".join(t.name for t in agent_tools),
            "bot_name": resolved_bot_name,
            "business_name": resolved_business,
            "persona": resolved_persona,
        },
    )

    react_agent = create_react_agent(
        llm=llm,
        tools=agent_tools,
        prompt=prompt,
    )

    return AgentExecutor(
        agent=react_agent,
        tools=agent_tools,
        verbose=verbose,
        max_iterations=max_iterations,
        handle_parsing_errors=True,
        return_intermediate_steps=False,
    )


def run_agent(agent: AgentExecutor, user_input: str, chat_history: list = None) -> str:
    """
    Run the agent with a user message and return the response text.

    Args:
        agent: The AgentExecutor to use.
        user_input: The user's message.
        chat_history: List of previous messages for context.

    Returns:
        str: The agent's response.
    """
    try:
        result = agent.invoke({
            "input": user_input,
            "chat_history": chat_history or [],
        })
        return result.get("output", "I'm sorry, I couldn't generate a response. Please try again.")
    except Exception as e:
        return f"I encountered an error: {str(e)}. Please try rephrasing your question."
