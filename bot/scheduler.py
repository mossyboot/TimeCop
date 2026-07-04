import datetime
import functools
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from bot.calendar_client import get_events
from bot.config import AppConfig
from bot.notifications import build_weekly_digest, build_monthly_digest, build_today_digest, build_escalation_alert
from bot.priority import color_priority

logger = logging.getLogger("timecop")


def report_errors(job_name: str):
    """Catch exceptions in a scheduled job, log them, and post a visible notice
    to the configured Discord channel instead of failing silently in the background."""
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(client, service, config, *args, **kwargs):
            try:
                await func(client, service, config, *args, **kwargs)
            except Exception:
                logger.exception("%s failed", job_name)
                channel = client.get_channel(config.discord.channel_id)
                if channel is not None:
                    await channel.send(f"TimeCop: `{job_name}` failed — check the logs.")
        return wrapper
    return decorator


@report_errors("Weekly digest")
async def send_weekly_digest(client, service, config):
    now = datetime.datetime.now(datetime.timezone.utc)
    time_min = now.isoformat()
    time_max = (now + datetime.timedelta(days=7)).isoformat()
    events = get_events(service, config.calendar.calendar_id, time_min, time_max)
    embed = build_weekly_digest(events)
    channel = client.get_channel(config.discord.channel_id)
    await channel.send(embed=embed)

@report_errors("Monthly digest")
async def send_monthly_digest(client, service, config):
    now = datetime.datetime.now(datetime.timezone.utc)
    time_min = now.isoformat()
    time_max = (now + datetime.timedelta(days=30)).isoformat()
    events = get_events(service, config.calendar.calendar_id, time_min, time_max)
    embed = build_monthly_digest(events)
    channel = client.get_channel(config.discord.channel_id)
    await channel.send(embed=embed)

def should_alert_today(event_date: datetime.date, today: datetime.date, tier: str, config: AppConfig) -> bool:
    days_until = (event_date - today).days
    if tier == "Critical":
        return 0 <= days_until <= config.escalation.critical.daily_alert_days_before
    elif tier == "Important":
        return days_until in config.escalation.important.standalone_alert_days
    return False


def _event_date(event: dict) -> datetime.date:
    start = event["start"]
    if "dateTime" in start:
        return datetime.datetime.fromisoformat(start["dateTime"]).date()
    return datetime.date.fromisoformat(start["date"])


@report_errors("Today digest")
async def send_today_digest(client, service, config):
    now = datetime.datetime.now(datetime.timezone.utc)
    time_min = now.isoformat()
    time_max = (now + datetime.timedelta(days=1)).isoformat()
    events = get_events(service, config.calendar.calendar_id, time_min, time_max)
    embed = build_today_digest(events)
    channel = client.get_channel(config.discord.channel_id)
    await channel.send(embed=embed)


@report_errors("Escalation check")
async def check_escalations(client, service, config):
    today = datetime.datetime.now(datetime.timezone.utc).date()
    now = datetime.datetime.now(datetime.timezone.utc)
    time_min = now.isoformat()
    time_max = (now + datetime.timedelta(days=30)).isoformat()
    events = get_events(service, config.calendar.calendar_id, time_min, time_max)
    channel = client.get_channel(config.discord.channel_id)

    for event in events:
        tier = color_priority(event.get("colorId"))
        if tier not in ("Critical", "Important"):
            continue
        event_date = _event_date(event)
        if should_alert_today(event_date, today, tier, config):
            days_until = (event_date - today).days
            embed = build_escalation_alert(event, days_until, tier)
            await channel.send(embed=embed)

def start_scheduler(client, service, config):
    scheduler = AsyncIOScheduler()

    weekly = config.schedule.weekly_digest
    hour, minute = map(int, weekly.time.split(":"))
    scheduler.add_job(
        send_weekly_digest,
        CronTrigger(day_of_week=weekly.day[:3], hour=hour, minute=minute),
        args=[client, service, config],
    )

    monthly = config.schedule.monthly_digest
    hour, minute = map(int, monthly.time.split(":"))
    scheduler.add_job(
        send_monthly_digest,
        CronTrigger(day=monthly.day, hour=hour, minute=minute),
        args=[client, service, config],
    )

    escalation = config.schedule.escalation_check
    hour, minute = map(int, escalation.time.split(":"))
    scheduler.add_job(
        check_escalations,
        CronTrigger(hour=hour, minute=minute),
        args=[client, service, config],
    )

    today = config.schedule.today_digest
    hour, minute = map(int, today.time.split(":"))
    scheduler.add_job(
        send_today_digest,
        CronTrigger(hour=hour, minute=minute),
        args=[client, service, config],
    )

    scheduler.start()