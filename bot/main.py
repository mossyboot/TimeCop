import logging

import discord
from bot.calendar_client import get_calendar_service
from bot.config import Settings, load_config
from bot.scheduler import start_scheduler

logging.basicConfig(level=logging.INFO)


class MyClient(discord.Client):
    def __init__(self, *args, service, config, **kwargs):
        super().__init__(*args, **kwargs)
        self.service = service
        self.config = config
        self.scheduler_started = False

    async def on_ready(self):
        print(f'Logged on as {self.user}!')
        if not self.scheduler_started:
            start_scheduler(self, self.service, self.config)
            self.scheduler_started = True

    async def on_message(self, message):
        print(f'Message from {message.author}: {message.content}')

intents = discord.Intents.default()
intents.guilds = True
intents.message_content = True

settings = Settings()
config = load_config()
service = get_calendar_service(settings.google_credentials_path, settings.google_token_path)

client = MyClient(intents=intents, service=service, config=config)
client.run(settings.discord_token)



