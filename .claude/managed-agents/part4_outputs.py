"""Part 4: outputs. Fetch the draft entries a session wrote to /mnt/session/outputs/, check them locally, then the
commander (or the owner) commits them to the Claude branch with real IDs from next_entry_id.

  python3 part4_outputs.py [session_id]   # defaults to the last commander session
"""
import sys
import time

from config import HERE, client, load_state
from tools import check_evidence, check_ids

OUT = HERE / "outputs"  # git-ignored


def collect_outputs(c, session_id):
    dest = OUT / session_id
    dest.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):  # output files appear a few seconds after the session goes idle
        files = c.beta.files.list(scope_id=session_id, betas=["managed-agents-2026-04-01"]).data
        if files:
            break
        time.sleep(3)
    for f in files:
        target = (dest / f.filename).resolve()
        if dest.resolve() not in target.parents:
            print(f"skipped {f.filename}: path outside {dest}")
            continue
        c.beta.files.download(f.id).write_to_file(target)
        print(f"saved {target}")
    return dest


def main():
    sid = sys.argv[1] if len(sys.argv) > 1 else load_state()["last_session"]
    collect_outputs(client(), sid)
    for check in (check_evidence, check_ids):
        r = check()
        print(f"{check.__name__}: {'ok' if r['ok'] else 'FAIL'}\n{r['output']}")


if __name__ == "__main__":
    main()
