"""Part 3: memory stores. A read-only reference store (Evidence.md, PROGRESS.md, AGENTS.md) and a read-write notebook.

Never put credentials or game bytes in a store: memories are replayed into every later session.

  python3 part3_memory.py setup     # create both stores and seed the reference store
  python3 part3_memory.py refresh   # re-seed the reference store after the branch moves
"""
import argparse

from config import READ_ONLY_MEMORY, REPO, client, load_state, name, save_state


def setup(c):
    ref = c.beta.memory_stores.create(
        name=name("reference"),
        description="Read-only copies of Evidence.md, docs/PROGRESS.md and AGENTS.md from the Claude branch. "
                    "Check before starting a task; the repo checkout is authoritative if they differ.")
    notebook = c.beta.memory_stores.create(
        name=name("notebook"),
        description="Working notes: open questions, dead ends, which clips and methods were already read. "
                    "No game bytes, no keys, no more than 15 quoted lines per note.")
    save_state(memory_reference=ref.id, memory_notebook=notebook.id)
    seed(c, ref.id)


def seed(c, store_id):
    existing = {m.path: m.id for m in c.beta.memory_stores.memories.list(store_id) if m.type == "memory"}
    for rel in READ_ONLY_MEMORY:
        path, content = f"/{rel}", (REPO / rel).read_text(encoding="utf-8")
        if path in existing:
            c.beta.memory_stores.memories.update(existing[path], memory_store_id=store_id, content=content)
        else:
            c.beta.memory_stores.memories.create(store_id, path=path, content=content)


def memory_resources():
    s = load_state()
    if "memory_reference" not in s:
        return []
    return [
        {"type": "memory_store", "memory_store_id": s["memory_reference"], "access": "read_only",
         "instructions": "Evidence log, task board and agent rules. Read AGENTS.md's hard rules first."},
        {"type": "memory_store", "memory_store_id": s["memory_notebook"], "access": "read_write",
         "instructions": "Your notebook. Record what you read and what is still open."},
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["setup", "refresh"])
    a = ap.parse_args()
    c = client()
    if a.cmd == "setup":
        setup(c)
    else:
        seed(c, load_state()["memory_reference"])


if __name__ == "__main__":
    main()
