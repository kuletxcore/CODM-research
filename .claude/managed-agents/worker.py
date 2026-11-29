"""Self-hosted sandbox worker for binary work: tools run here, on the owner's machine, in this checkout.

Game files stay in the git-ignored workspace/ (scripts/assemble_apk.sh puts them there). Only tool inputs and outputs
reach Anthropic, so quote at most 15 lines from them (AGENTS.md rule 2).

Needs ANTHROPIC_ENVIRONMENT_KEY (from the Console, on the self-hosted environment's page) and
ANTHROPIC_ENVIRONMENT_ID (env_self_hosted in .state.json). Ctrl-C stops it cleanly.

  python3 worker.py
"""
import asyncio
import contextlib
import os
import signal

from anthropic import AsyncAnthropic
from anthropic.lib.environments import EnvironmentWorker

from config import REPO


async def main():
    key = os.environ["ANTHROPIC_ENVIRONMENT_KEY"]
    async with AsyncAnthropic(auth_token=key) as c:
        worker = EnvironmentWorker(c, environment_id=os.environ["ANTHROPIC_ENVIRONMENT_ID"],
                                   environment_key=key, workdir=str(REPO))
        task = asyncio.create_task(worker.run())
        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, task.cancel)  # cancel, don't kill: lets it upload memory changes
        with contextlib.suppress(asyncio.CancelledError):
            await task


if __name__ == "__main__":
    asyncio.run(main())
