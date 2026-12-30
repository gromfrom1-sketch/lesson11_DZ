from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
import chromadb

HERE = Path(__file__).parent
LESSON10 = HERE.parent / "lesson10_DZ"

load_dotenv(HERE / ".env")
load_dotenv(LESSON10 / ".env")
client = genai.Client(
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(
            attempts=6,
            initial_delay=5,
            max_delay=60,
            http_status_codes=[429, 500, 503],
        )
    )
)

MODEL = "gemini-3.5-flash-lite"
EMBED_MODEL = "gemini-embedding-001"
EMBED_DIM = 768

CHROMA_PATH = str(LESSON10 / "chroma_db")
COLLECTION_NAME = "kb_gemini001_768"

chroma = chromadb.PersistentClient(path=CHROMA_PATH)
collection = chroma.get_collection(COLLECTION_NAME)


def embed_query(text):
    r = client.models.embed_content(
        model=EMBED_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=EMBED_DIM,
        ),
    )
    return r.embeddings[0].values
