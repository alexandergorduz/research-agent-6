from pydantic import SecretStr
from pydantic_settings import BaseSettings




class Settings(BaseSettings):

    openai_api_key: SecretStr
    regular_model_name: str
    embedding_model_name: str

    model_config = {"env_file": ".env"}



settings = Settings()



RECURSION_LIMIT = 64

MAX_SEARCH_RESULTS = 3

MAX_URL_CONTENT_LENGTH = 5000

CHUNK_SIZE = 500

CHUNK_OVERLAP = 100

RETRIEVAL_TOP_K = 10

RERANK_TOP_N = 3

DATA_DIR = "data"

INDEX_DIR = "data/index"

CHUNKS_DIR = "data/chunks"

OUTPUT_DIR = "output"