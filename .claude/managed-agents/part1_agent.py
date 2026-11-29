"""Part 1: environment, one research agent, the research-task skill, local custom tools, one session and its event loop.

Fill in on Thursday following the workshop's part 1. Binary work needs a self-hosted sandbox environment (README.md)."""
from config import BETA, HANDLE, INVESTIGATOR_MODEL, SYSTEM_PROMPT
from tools import TOOLS, dispatch


def create_environment(client):
    raise NotImplementedError("self-hosted for research-task, cloud for footage; name it f'{HANDLE}-env'")


def create_agent(client, env_id):
    raise NotImplementedError("model, SYSTEM_PROMPT, research-task skill, TOOLS as custom tools; name f'{HANDLE}-research'")


def run_session(client, agent_id, task):
    """Start a session on one claimed T-n task; on each custom-tool event call dispatch(name, args) and send the result back."""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("not wired yet: see the NotImplementedError notes")
