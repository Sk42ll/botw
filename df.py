import discord
from discord.ext import commands
import sa
import base64
from discord import utils

encode_token = sa.encoded_token
Token = base64.b64decode(encode_token).decode()

bot = commands.Bot(command_prefix='!', intents=discord.Intents.all())

P1 = 'Играющий'


@bot.event
async def on_ready():
    print(f'Бот {bot.user} запущен!!')
    print(f'ID бота: {bot.user.id}')
    # Проверяем права бота на серверах
    for guild in bot.guilds:
        perms = guild.me.guild_permissions
        print(f"Сервер: {guild.name}")
        print(f"Права администратора: {perms.administrator}")
        print(f"Право управлять ролями: {perms.manage_roles}")
        print("---")


@bot.command()
@commands.has_permissions(administrator=True)
async def setup(ctx):
    cn1 = 'addrolebot'
    ec1 = discord.utils.get(ctx.guild.channels, name=cn1)

    if ec1:
        channel = ec1
        await ctx.send(f'Использую существующий канал {channel.mention}')
    else:
        channel = await ctx.guild.create_text_channel(cn1)
        await ctx.send(f'Создан новый канал {channel.mention}')

    # Настройка прав доступа
    evr1 = ctx.guild.default_role
    ovwrt = {
        evr1: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            read_message_history=True,
            add_reactions=True,
            manage_messages=False,
            manage_channels=False,
            mention_everyone=False,
            attach_files=False,
            embed_links=False
        ),
        ctx.guild.me: discord.PermissionOverwrite(  # Добавляем права для бота
            view_channel=True,
            send_messages=True,
            read_message_history=True,
            manage_messages=True,
            manage_roles=True
        )
    }
    await channel.edit(overwrites=ovwrt)

    # Создание роли, если её нет
    role = discord.utils.get(ctx.guild.roles, name=P1)
    if not role:
        role = await ctx.guild.create_role(name=P1, color=discord.Color.green())
        await ctx.send(f"Создана роль {role.mention}")

    # Отправка инструкции в канал
    embed = discord.Embed(
        title='Получить роль?',
        description=f'Напишите `!роль` в этом чате, чтобы получить роль {role.mention}',
        color=0x00ff00
    )
    embed.add_field(
        name='Что даёт роль?',
        value='Доступ к другим каналам сервера',
        inline=False
    )
    await channel.send(embed=embed)


@bot.command()
async def роль(ctx):
    # Проверяем, что команда вызвана в правильном канале
    if 'addrolebot' not in ctx.channel.name:
        await ctx.send('Эту команду можно использовать только в специальном канале для получения роли!',
                       delete_after=10)
        try:
            await ctx.message.delete()
        except:
            pass
        return

    role = discord.utils.get(ctx.guild.roles, name=P1)

    if not role:
        await ctx.send('Роль не найдена! Обратитесь к администратору.')
        return

    # Проверяем права бота
    if not ctx.guild.me.guild_permissions.manage_roles:
        await ctx.send("❌ У бота нет прав на управление ролями!")
        return

    # Проверяем иерархию ролей
    if role.position >= ctx.guild.me.top_role.position:
        await ctx.send("❌ Роль бота слишком низкая для выдачи этой роли!")
        return

    if role in ctx.author.roles:
        await ctx.send('У вас уже есть эта роль.')
    else:
        try:
            await ctx.author.add_roles(role)
            embed = discord.Embed(
                title='Поздравляем',
                description=f'Вы получили роль {role.mention}',
                color=0x00ff00
            )
            embed.add_field(
                name='Что дальше?',
                value='Теперь у вас есть доступ к другим каналам сервера.',
                inline=False
            )
            await ctx.send(embed=embed)
        except discord.Forbidden as e:
            await ctx.send(f"❌ Ошибка прав: {e}")
        except Exception as e:
            await ctx.send(f"❌ Неизвестная ошибка: {e}")


@bot.command()
@commands.has_permissions(manage_messages=True)
async def очистить(ctx, amount: int = 10):
    await ctx.channel.purge(limit=amount + 1)
    msg = await ctx.send(f'Удалено {amount} сообщений', delete_after=5)


bot.run(Token)