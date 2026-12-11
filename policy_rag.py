from pathlib import Path
from langchain_core.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter

POLICY_DIR = Path(__file__).parent / "policies"

# 1–2. Load and chunk (runs once, when the file is imported)
splitter = MarkdownHeaderTextSplitter(headers_to_split_on=[("#", "policy_name"), ("##", "section")])
chunks = []
for file in POLICY_DIR.glob("*.md"):
    product = file.stem.replace("_policy", "").capitalize()
    for chunk in splitter.split_text(file.read_text(encoding="utf-8")):
        chunk.metadata["product"] = product
        chunks.append(chunk)

# 3–4. Embed and store
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
vector_store = InMemoryVectorStore.from_documents(chunks, embeddings)


@tool
def search_policy(query: str, product: str) -> str:
    """Search the official policy wording for coverage rules, exclusions, waiting periods,
    grace periods and claim conditions. Use this BEFORE deciding whether a claim is covered.
    product must be one of: 'Home', 'Motor', 'Health' (get it from get_claim first).
    Example: query='waiting period for knee replacement', product='Health'.
    Always cite the clause numbers returned."""
    product = product.strip().capitalize()
    if product not in {"Home", "Motor", "Health"}:
        return "Error: product must be 'Home', 'Motor' or 'Health'."

    results = vector_store.similarity_search(
        query, k=2, filter=lambda doc: doc.metadata["product"] == product
    )
    return "\n\n".join(
        f"[{d.metadata['product']} policy – {d.metadata['section']}]\n{d.page_content}"
        for d in results
    )