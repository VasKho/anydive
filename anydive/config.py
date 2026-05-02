import logging
import os

import dotenv

dotenv.load_dotenv()
disable_docs = os.getenv("DISABLE_DOCS", None)

if not disable_docs:
    DOCS_URL = "/docs"
    REDOC_URL = "/redocs"
else:
    DOCS_URL = None
    REDOC_URL = None

LLM_SERVICE_URL = os.getenv("LLM_SERVICE_URL", "http://localhost:8000")
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "qwen35-2b")

RERANKER_URL = os.getenv("RERANKER_URL", "http://localhost:8888")
RERANKER_MODEL_NAME = os.getenv("RERANKER_MODEL_NAME", "bge-reranker")


logging.basicConfig(
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO").upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)
