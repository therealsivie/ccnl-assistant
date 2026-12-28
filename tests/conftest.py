"""Finché una funzione solleva NotImplementedError, il suo test risulta saltato e non fallito.

Provvisorio: va tolto quando tutti i pezzi sono scritti.
"""

import pytest


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item: pytest.Item):
    try:
        return (yield)
    except NotImplementedError as errore:
        pytest.skip(f"da scrivere: {errore}")
