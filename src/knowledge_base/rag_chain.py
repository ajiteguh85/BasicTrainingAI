"""
Knowledge Base with RAG (Retrieval-Augmented Generation).

The bot can answer business-specific questions by searching through:
  - FAQ documents
  - Product catalog
  - SOPs / policies
  - Any custom text you provide

Stack:
  - HuggingFace all-MiniLM-L6-v2  : Free embeddings (no API key needed)
  - ChromaDB                        : Local vector database
  - LangChain RetrievalQA           : RAG chain

Usage:
    kb = create_knowledge_base()
    kb.add_texts(["Our return policy is 7 days...", "We ship via JNE..."])
    answer = kb.query("What is your return policy?")
"""

import os
from typing import List, Optional
from pathlib import Path
from dotenv import load_dotenv

from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
from langchain.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate

from src.core.llm import get_llm

load_dotenv()


# ── RAG Prompt ─────────────────────────────────────────────────────────────
RAG_PROMPT_TEMPLATE = """You are a helpful customer service assistant.
Use the following information from our knowledge base to answer the customer's question.
If the information is not in the provided context, say you don't have that specific information
and suggest contacting support.

Context from Knowledge Base:
{context}

Customer Question: {question}

Answer (be concise and helpful):"""


class KnowledgeBase:
    """
    A RAG-powered knowledge base for your chatbot.

    Stores documents as embeddings in ChromaDB and retrieves
    the most relevant ones to augment LLM responses.
    """

    def __init__(
        self,
        persist_directory: str = None,
        embedding_model: str = None,
        collection_name: str = "chatbot_kb",
    ):
        self.persist_dir = persist_directory or os.getenv(
            "CHROMA_DB_PATH", "./data/chroma_db"
        )
        self.embedding_model_name = embedding_model or os.getenv(
            "EMBEDDING_MODEL", "all-MiniLM-L6-v2"
        )
        self.collection_name = collection_name

        # Initialize HuggingFace embeddings (free, local)
        self.embeddings = HuggingFaceEmbeddings(
            model_name=self.embedding_model_name,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )

        # Load or create ChromaDB
        Path(self.persist_dir).mkdir(parents=True, exist_ok=True)
        self.vectorstore = Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embeddings,
            persist_directory=self.persist_dir,
        )

        # Build QA chain
        self._qa_chain = None

    def add_texts(self, texts: List[str], metadatas: Optional[List[dict]] = None) -> None:
        """
        Add text documents to the knowledge base.

        Args:
            texts: List of text strings to embed and store.
            metadatas: Optional metadata for each text (source, category, etc.).

        Example:
            >>> kb.add_texts([
            ...     "Our hoodie comes in sizes S, M, L, XL.",
            ...     "Return policy: 7 days, unused, original packaging.",
            ... ])
        """
        self.vectorstore.add_texts(texts=texts, metadatas=metadatas)
        self._qa_chain = None  # Reset chain to reflect new data
        print(f"✅ Added {len(texts)} documents to knowledge base.")

    def add_documents(self, documents: List[Document]) -> None:
        """Add LangChain Document objects to the knowledge base."""
        self.vectorstore.add_documents(documents)
        self._qa_chain = None
        print(f"✅ Added {len(documents)} documents to knowledge base.")

    def load_from_file(self, file_path: str, chunk_size: int = 500) -> None:
        """
        Load and index a text file into the knowledge base.

        Args:
            file_path: Path to .txt or .md file.
            chunk_size: Characters per chunk.
        """
        from langchain.text_splitter import RecursiveCharacterTextSplitter

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=50,
        )
        chunks = splitter.split_text(content)
        source = Path(file_path).name
        metadatas = [{"source": source} for _ in chunks]
        self.add_texts(chunks, metadatas)

    def load_from_json(self, file_path: str, text_key: str = "content") -> None:
        """
        Load FAQ or catalog data from a JSON file.

        Args:
            file_path: Path to JSON file.
            text_key: Key containing the text content in each item.
        """
        import json
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        items = data if isinstance(data, list) else data.get("faqs", data.get("items", []))
        texts = []
        metadatas = []

        for item in items:
            if isinstance(item, dict):
                if "question" in item and "answer" in item:
                    text = f"Q: {item['question']}\nA: {item['answer']}"
                elif text_key in item:
                    text = item[text_key]
                else:
                    text = str(item)
                texts.append(text)
                metadatas.append({"source": Path(file_path).name})

        self.add_texts(texts, metadatas)

    def query(self, question: str, k: int = 3) -> str:
        """
        Query the knowledge base and get an AI-generated answer.

        Args:
            question: The customer's question.
            k: Number of relevant documents to retrieve.

        Returns:
            str: AI-generated answer based on knowledge base.
        """
        if self._qa_chain is None:
            self._build_qa_chain(k=k)

        try:
            result = self._qa_chain.invoke({"query": question})
            return result.get("result", "I don't have information about that.")
        except Exception as e:
            return f"Sorry, I couldn't search the knowledge base: {str(e)}"

    def similarity_search(self, query: str, k: int = 3) -> List[Document]:
        """Get the most relevant documents without generating an answer."""
        return self.vectorstore.similarity_search(query, k=k)

    def get_retriever(self, k: int = 3):
        """Get a LangChain retriever for use in chains."""
        return self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k},
        )

    def _build_qa_chain(self, k: int = 3) -> None:
        """Build the RetrievalQA chain."""
        llm = get_llm(temperature=0.3)
        prompt = PromptTemplate(
            template=RAG_PROMPT_TEMPLATE,
            input_variables=["context", "question"],
        )
        self._qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=self.get_retriever(k=k),
            chain_type_kwargs={"prompt": prompt},
        )

    def document_count(self) -> int:
        """Return the number of documents in the knowledge base."""
        try:
            return self.vectorstore._collection.count()
        except Exception:
            return 0


def create_knowledge_base(
    data_dir: str = "./data",
    persist_dir: str = None,
    auto_load: bool = True,
) -> KnowledgeBase:
    """
    Create and optionally pre-populate a KnowledgeBase.

    Args:
        data_dir: Directory containing FAQ, catalog, SOP files.
        persist_dir: Where to store ChromaDB files.
        auto_load: If True, automatically loads all data files from data_dir.

    Returns:
        KnowledgeBase: Ready-to-use knowledge base.

    Example:
        >>> kb = create_knowledge_base()
        >>> print(kb.query("What sizes does the hoodie come in?"))
    """
    kb = KnowledgeBase(persist_directory=persist_dir)

    if auto_load and os.path.exists(data_dir):
        data_path = Path(data_dir)

        # Load FAQ JSON
        faq_file = data_path / "sample_faq.json"
        if faq_file.exists() and kb.document_count() == 0:
            print(f"📚 Loading FAQ from {faq_file}...")
            kb.load_from_json(str(faq_file))

        # Load SOP text
        sop_file = data_path / "sample_sop.txt"
        if sop_file.exists() and kb.document_count() < 10:
            print(f"📋 Loading SOP from {sop_file}...")
            kb.load_from_file(str(sop_file))

    print(f"✅ Knowledge base ready — {kb.document_count()} documents indexed.")
    return kb
