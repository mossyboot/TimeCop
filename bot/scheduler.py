import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from bot.calendar_client import get_events
from bot.notifications import build_weekly_digest, build_monthly_digest

async def send_weekly_digest(client, service, config):
    now = datetime.datetime.now(datetime.timezone.utc)
    time_min = now.isoformat()
    time_max = (now + datetime.timedelta(days=7)).isoformat()
    events = get_events(service, config.calendar.calendar_id, time_min, time_max)
    embed = build_weekly_digest(events)
    channel = client.get_channel(config.discord.channel_id)
    await channel.send(embed=embed)

async def send_monthly_digest(client, service, config):
    now = datetime.datetime.now(datetime.timezone.utc)
    time_min = now.isoformat()
    time_max = (now + datetime.timedelta(days=30)).isoformat()
    events = get_events(service, config.calendar.calendar_id, time_min, time_max)
    embed = build_monthly_digest(events)
    channel = client.get_channel(config.discord.channel_id)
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
    scheduler.start()