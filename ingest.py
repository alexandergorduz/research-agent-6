import json
from pathlib import Path

from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import settings, DATA_DIR, INDEX_DIR, CHUNKS_DIR, CHUNK_SIZE, CHUNK_OVERLAP




def ingest():

    data_path = Path(DATA_DIR)

    index_path = Path(INDEX_DIR)

    chunks_path = Path(CHUNKS_DIR)

    index_path.mkdir(parents=True, exist_ok=True)

    chunks_path.mkdir(parents=True, exist_ok=True)

    embeddings = OpenAIEmbeddings(
        api_key=settings.openai_api_key.get_secret_value(),
        model=settings.embedding_model_name
    )

    documents = []

    for document in data_path.rglob("*.pdf"):

        documents.extend(PyPDFLoader(document).load())

    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)

    chunks = splitter.split_documents(documents)

    vectorstore = FAISS.from_documents(chunks, embeddings)

    vectorstore.save_local(str(index_path), index_name="index")

    chunks = [
        {
            "page_content": chunk.page_content,
            "metadata": dict(chunk.metadata)
        }
        for chunk in chunks
    ]

    with open(chunks_path / "chunks.json", "w", encoding="utf-8") as file:
        json.dump(chunks, file, ensure_ascii=False, indent=2)



if __name__ == "__main__":

    ingest()