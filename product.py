"""Engine identity from authoritative package metadata."""
from pathlib import Path
from felina_fetcher.engine_api import engine_identity

PRODUCT = engine_identity(Path(__file__).resolve().parent)
