import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os

load_dotenv()
token = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
intents.members =  True

bot = commands.Bot(command_prefix='!', intents=intents)

role = "GOAT"

@bot.event
async def on_ready():
    print(f"The Bot is Active, {bot.user.name}")

@bot.event
async def on_member_join(member):
    await member.send(f"Salem kho installer roh7k l3ziz {member.name}")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    
    if "nikmok" in message.content.lower():
        await message.delete()
        await message.channel.send(f"{message.author.mention} - mty7ch kho, zyir rohk")
    
    await bot.process_commands(message)

@bot.command()
async def salem(ctx):
    await ctx.send(f"Salem alykoum {ctx.author.mention}!")

@bot.command()
async def assign(ctx):
    role_assign = discord.utils.get(ctx.guild.roles, name=role)
    if role_assign:
        await ctx.author.add_roles(role_assign)
        await ctx.send(f"{ctx.author.mention} you are the {role}")
    else:
        await ctx.send("Role does not exist")

@bot.command()
async def remove(ctx):
    role_assign = discord.utils.get(ctx.guild.roles, name=role)
    if role_assign:
        await ctx.author.remove_roles(role_assign)
        await ctx.send(f"{ctx.author.mention} is not the goat anymore")
    else:
        await ctx.send("Role does not exist")

@bot.command()
@commands.has_role(role)
async def secret(ctx):
    await ctx.send("Welcome to the Goat Club")

@secret.error
async def secret_error(ctx, error):
    if isinstance(error, commands.MissingRole):
        await ctx.send("You are not the goat, you can't do that")

@bot.command()
async def dm(ctx, *, msg):
    await ctx.author.send(f"You said {msg}")

@bot.command()
async def reply(ctx):
    await ctx.reply("this is a reply to your message")

@bot.command()
async def poll(ctx, *, question):
    embed = discord.Embed(title="New Poll", description=question)
    poll_message = await ctx.send(embed=embed)
    await poll_message.add_reaction("🟢")
    await poll_message.add_reaction("🔴")


bot.run(token, log_handler=handler, log_level=logging.DEBUG)