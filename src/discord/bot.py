import discord

class MyClient(discord.Client):
    async def on_ready(self):
        print(f'Logged in as {self.user}')

    async def on_message(self, message):
        print(f"Message from {message.author}: {message.content}")

intents = discord.Intents.default()
intents.message_content = True
 
client = MyClient(intents=intents)
client.run('MTQ2OTM1OTUxMTkzNTM4NTYyMA.G8fYn-.Sm5scYyBnPD5a0JjFkkpaXl1MKJbhrKb4KDfWs')
