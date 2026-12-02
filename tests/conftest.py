import pytest
from django.core.cache import cache


@pytest.fixture(autouse=True)
def _cache_limpo():
    """O cache (ADR 0030) vive fora da transação do teste: sem limpar, um teste herda o
    status de outro (no SQLite os ids se repetem entre testes)."""
    cache.clear()
    yield
    cache.clear()
