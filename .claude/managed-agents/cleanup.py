"""Remove only what this setup created: resources whose name starts with HANDLE.

Sessions, environments and memory stores are deleted; agents can only be archived. Lists first and asks before
anything goes, unless --yes.

  python3 cleanup.py [--yes]
"""
import sys

from config import HANDLE, STATE, client


def mine(items, attr="name"):
    return [i for i in items
            if (getattr(i, attr, None) or "").startswith(HANDLE) and getattr(i, "archived_at", None) is None]


def main():
    c = client()
    plan = [
        ("session", mine(c.beta.sessions.list(), "title"), lambda i: c.beta.sessions.delete(session_id=i.id)),
        ("agent", mine(c.beta.agents.list()), lambda i: c.beta.agents.archive(i.id)),
        ("memory store", mine(c.beta.memory_stores.list()), lambda i: c.beta.memory_stores.delete(i.id)),
        ("environment", mine(c.beta.environments.list()), lambda i: c.beta.environments.delete(i.id)),
    ]
    for kind, items, _ in plan:
        for i in items:
            print(f"{kind}: {i.id} {getattr(i, 'name', None) or getattr(i, 'title', '')}")
    if "--yes" not in sys.argv and input("Delete/archive all of the above? [y/N] ").strip().lower() != "y":
        return
    for _, items, act in plan:
        for i in items:
            act(i)
    STATE.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
