
"""
RAG layer: Bank policy documents -> chunks -> embeddings -> Chroma DB.

Build index:
python -m app.rag.vector_store
"""

from langchain_community.document_loaders import (
    DirectoryLoader,
    TextLoader
)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

from app.config import (
    POLICY_DIR,
    CHROMA_DIR,
    EMBEDDING_MODEL,
    GEMINI_API_KEY
)


COLLECTION = "bank_policies"


# ---------- 1. Gemini Embeddings ----------

def _embeddings():

    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY missing. Check your .env file."
        )

    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=GEMINI_API_KEY
    )


# ---------- 2. Build Index ----------

def build_index() -> int:
    """
    Load -> Split -> Embed -> Store.
    Returns number of chunks stored.
    """

    # Load markdown policy files
    docs = DirectoryLoader(
        str(POLICY_DIR),
        glob="*.md",
        loader_cls=TextLoader
    ).load()

    if not docs:
        raise ValueError(
            f"No policy markdown files found in {POLICY_DIR}"
        )

    # Split documents into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(docs)

    # Create Chroma store
    store = get_store()

    # Remove old documents
    store.reset_collection()

    # Save new documents
    store.add_documents(chunks)

    return len(chunks)


# ---------- 3. Get Chroma Store ----------

def get_store() -> Chroma:

    return Chroma(
        collection_name=COLLECTION,
        embedding_function=_embeddings(),
        persist_directory=str(CHROMA_DIR)
    )


# ---------- 4. Search Policies ----------

def search_policies(
    question: str,
    k: int = 3
) -> str:
    """
    Return top matching policy chunks with source filenames.
    """

    results = get_store().similarity_search(
        question,
        k=k
    )

    return "\n\n".join(
        f"[Source: {d.metadata.get('source', '').split('/')[-1]}]\n"
        f"{d.page_content}"
        for d in results
    )


# ---------- 5. Run Directly ----------

if __name__ == "__main__":

    count = build_index()

    print(
        f"Indexed {count} chunks into Chroma at {CHROMA_DIR}"
    )
