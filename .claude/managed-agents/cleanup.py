"""Delete only resources whose name starts with HANDLE: sessions, uploaded files, memory stores, agents, environments."""
from config import HANDLE


def cleanup(client):
    raise NotImplementedError(f"filter every list by name.startswith({HANDLE!r}) before deleting")
