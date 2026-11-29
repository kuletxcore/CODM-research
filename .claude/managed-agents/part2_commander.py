"""Part 2: a commander reads docs/PROGRESS.md and the open issues and gives each investigator one claimed task.

Only the commander calls next_entry_id and commits, so parallel investigators never collide on IDs."""
from config import COMMANDER_MODEL, HANDLE, INVESTIGATOR_MODEL


def create_commander(client, env_id, investigator_ids):
    raise NotImplementedError("roster of investigators, each a thread; name f'{HANDLE}-commander'")
