"""Hermes Crons pillar — APScheduler-backed task runner.

Each cron job stores a `prompt` that the agent will execute on schedule.
The scheduler runs in the background alongside the main Gateway.
"""
import asyncio
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from cortex.cron.store import get_cron_store
from cortex.memory.store import get_store as get_mem_store

log = logging.getLogger("cortex.cron")

_scheduler: AsyncIOScheduler | None = None


def _parse_cron(schedule: str) -> CronTrigger:
    """Accept '* * * * *' (5-field cron) or shorthand '@hourly'/'@daily'/'@weekly'."""
    shorthands = {
        "@hourly":  "0 * * * *",
        "@daily":   "0 0 * * *",
        "@midnight":"0 0 * * *",
        "@weekly":  "0 0 * * 0",
        "@monthly": "0 0 1 * *",
    }
    expr = shorthands.get(schedule, schedule)
    parts = expr.split()
    if len(parts) != 5:
        raise ValueError(f"Invalid cron expression: '{schedule}'")
    minute, hour, day, month, dow = parts
    return CronTrigger(minute=minute, hour=hour, day=day, month=month, day_of_week=dow)


async def _run_cron_job(name: str, prompt: str):
    from cortex.runner import AgentRunner
    from cortex.session import SessionStore

    log.info("Running cron job '%s': %s", name, prompt[:60])
    store = SessionStore()
    runner = AgentRunner(f"cron:{name}", store)
    try:
        result = await runner.run(prompt)
        get_mem_store().save(f"[cron:{name}] {result[:500]}", session_id=f"cron:{name}")
        get_cron_store().mark_ran(name)
        log.info("Cron '%s' completed.", name)
    except Exception as exc:
        log.error("Cron '%s' failed: %s", name, exc)


def get_scheduler() -> AsyncIOScheduler:
    global _scheduler
    if _scheduler is None:
        _scheduler = AsyncIOScheduler()
    return _scheduler


def load_all_crons():
    """Register every enabled cron from the store into APScheduler."""
    scheduler = get_scheduler()
    for job in get_cron_store().list_all():
        if job["enabled"]:
            _add_to_scheduler(job["name"], job["schedule"], job["prompt"])


def _add_to_scheduler(name: str, schedule: str, prompt: str):
    scheduler = get_scheduler()
    job_id = f"cron:{name}"
    try:
        trigger = _parse_cron(schedule)
        if scheduler.get_job(job_id):
            scheduler.remove_job(job_id)
        scheduler.add_job(
            _run_cron_job,
            trigger=trigger,
            id=job_id,
            args=[name, prompt],
            replace_existing=True,
        )
    except Exception as exc:
        log.warning("Could not schedule cron '%s': %s", name, exc)


def add_cron(name: str, schedule: str, prompt: str):
    get_cron_store().add(name, schedule, prompt)
    _add_to_scheduler(name, schedule, prompt)


def remove_cron(name: str) -> bool:
    removed = get_cron_store().remove(name)
    scheduler = get_scheduler()
    job_id = f"cron:{name}"
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)
    return removed


def start():
    scheduler = get_scheduler()
    if not scheduler.running:
        load_all_crons()
        scheduler.start()
        log.info("Cron scheduler started with %d jobs.", len(get_cron_store().list_all()))
