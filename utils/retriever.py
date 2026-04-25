import json
from pathlib import Path

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_classic.retrievers import ContextualCompressionRetriever, EnsembleRetriever
from langchain_classic.retrievers.document_compressors import CrossEncoderReranker
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
from langchain_community.retrievers import BM25Retriever

from config import settings, INDEX_DIR, CHUNKS_DIR, RETRIEVAL_TOP_K, RERANK_TOP_N




def get_retriever():

    index_path = Path(INDEX_DIR)

    chunks_path = Path(CHUNKS_DIR)

    embeddings = OpenAIEmbeddings(
        api_key=settings.openai_api_key.get_secret_value(),
        model=settings.embedding_model_name,
    )

    vectorstore = FAISS.load_local(
        str(index_path),
        embeddings,
        index_name="index",
        allow_dangerous_deserialization=True,
    )

    semantic_retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": RETRIEVAL_TOP_K}
    )

    with open(chunks_path / "chunks.json", "r", encoding="utf-8") as file:
        chunks = json.load(file)

    chunks = [
        Document(
            page_content=chunk["page_content"],
            metadata=chunk["metadata"]
        )
        for chunk in chunks
    ]

    bm25_retriever = BM25Retriever.from_documents(chunks)
    bm25_retriever.k = RETRIEVAL_TOP_K

    ensemble_retriever = EnsembleRetriever(
        retrievers=[semantic_retriever, bm25_retriever],
        weights=[0.5, 0.5]
    )

    reranker_model = HuggingFaceCrossEncoder(
        model_name="BAAI/bge-reranker-base"
    )

    compressor = CrossEncoderReranker(
        model=reranker_model,
        top_n=RERANK_TOP_N
    )

    final_retriever = ContextualCompressionRetriever(
        base_retriever=ensemble_retriever,
        base_compressor=compressor
    )

    return final_retriever