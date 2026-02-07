from typing import Optional

import discord
from discord import app_commands

MY_GUILD = discord.Object(id=1188433252587937912) # my guild id here

class MyClient(discord.Client):
    user: discord.ClientUser

    def __init__(self, *, intents: discord.Intents):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
    
    async def setup_hook(self):
        # This copies the global commands over to your guild.
        # In a production bot you should remove this and only use guild commands.
        self.tree.copy_global_to(guild=MY_GUILD)
        await self.tree.sync(guild=MY_GUILD)

intents = discord.Intents.default()
client = MyClient(intents=intents)



@client.event
# This event is called when the bot is ready to start working.
async def on_ready():
    print(f"Logged in as {client.user} ID: {client.user.id}")
    print("------")

@client.tree.command()
# Имя функций должно быть уникальным, так как оно используется в качестве идентификатора команды.
async def hello_user(interaction: discord.Interaction):
    """Says hello!"""
    await interaction.response.send_message(f"Hello, {interaction.user.mention}!")
    
@client.tree.command()
# с помощью декоратора @app_commands.describe() мы можем описать аргументы команды, чтобы пользователи понимали, что они делают.
@app_commands.describe(
    first_value='Первое значение, которое вы хотите добавить что-то',
    second_value='Значение, которое вы хотите добавить к первому значению'
)
async def add(interaction: discord.Interaction, first_value: int, second_value: int):
    """Adds two numbers together."""
    result = first_value + second_value
    await interaction.response.send_message(f'The result of adding {first_value} and {second_value} is {result}.')

@client.tree.command()
@app_commands.rename(
    text_to_send='text'
)
@app_commands.describe(
    text_to_send='Текст, который вы хотите отправить в чат'
)
async def send_text(interaction: discord.Interaction, text_to_send: str):
    await interaction.response.send_message(f'You sent: {text_to_send}')

@client.tree.command()
@app_commands.describe(
    user='Пользователь, чью дату регистрации вы хотите узнать'
)
async def joined(
    interaction: discord.Interaction,
    user: Optional[discord.Member] = None
):
    """Пользователь присоединился к серверу в определенную дату."""
    user = user or interaction.user
    
    assert isinstance(user, discord.Member) # User must be a member of the guild.

    if user.joined_at is None:
        await interaction.response.send_message(f'{user.mention} Не был зарегистрирован на сервере.')
    else:
        await interaction.response.send_message(f'{user.mention} присоединился к серверу {user.joined_at}')

@client.tree.context_menu(name='Show Join Date')
async def show_join_date(interaction: discord.Interaction, user: discord.Member):
    if user.joined_at is None:
        await interaction.response.send_message(f'{user} has no join date.')
    else:
        await interaction.response.send_message(f'{user} joined at {discord.utils.format_dt(user.joined_at)}')

@client.tree.context_menu(name='Report to Moderators')
async def report_to_moderators(interaction: discord.Interaction, message: discord.Message):
    # 1. Сначала проверяем, есть ли гильдия
    if interaction.guild is None:
        await interaction.response.send_message(
            'Эта команда может использоваться только на сервере.', ephemeral=True
        )
        return

    # 2. Ищем канал. ВАЖНО: Убедись, что ID канала правильный и это число (int), а не строка.
    # interaction.guild дает нам доступ к текущему серверу
    log_channel = interaction.guild.get_channel(1469379019743953175) # <-- ВСТАВЬ СЮДА ID КАНАЛА ЛОГОВ (ПКМ по каналу -> Копировать ID)

    if log_channel is None:
        await interaction.response.send_message('Канал логов не найден! Проверьте ID в коде.', ephemeral=True)
        return

    # 3. Формируем Embed
    embed = discord.Embed(
        title='🚨 Жалоба на сообщение',
        color=discord.Color.red()
    )
    # Исправленная ошибка с content
    if message.content:
        embed.description = message.content
    else:
        embed.description = "*В сообщении нет текста (возможно, картинка или вложение)*"

    embed.set_author(
        name=message.author.display_name,
        icon_url=message.author.display_avatar.url if message.author.display_avatar else None
    )
    embed.timestamp = interaction.created_at # Время жалобы

    # Добавляем того, КТО отправил жалобу
    embed.add_field(name="Отправил репорт", value=interaction.user.mention, inline=False)
    embed.add_field(name="Канал", value=message.channel.mention, inline=True)

    # Кнопка перехода
    url_view = discord.ui.View()
    url_view.add_item(discord.ui.Button(
        label='Перейти к сообщению',
        style=discord.ButtonStyle.link,
        url=message.jump_url
    ))

    # 4. Отправляем в канал логов
    await log_channel.send(embed=embed, view=url_view)

    # 5. И только в самом конце говорим пользователю, что все ок
    await interaction.response.send_message(
        f'Сообщение от {message.author.mention} отправлено модераторам.', ephemeral=True
    )




client.run('MTQ2OTM1OTUxMTkzNTM4NTYyMA.G8fYn-.Sm5scYyBnPD5a0JjFkkpaXl1MKJbhrKb4KDfWs')

