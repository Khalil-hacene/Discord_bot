import discord
import asyncio
import yt_dlp as youtube_dl
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os

# The part that give the bot the ability to play music in someone channel with youtube URL

youtube_dl.utils.bug_reports_message = lambda *args, **kwargs: ''

ytdl_format_options = {
    'format': 'bestaudio/best',
    'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
    'restrictfilenames': True,
    'noplaylist': True,
    'nocheckcertificate': True,
    'ignoreerrors': False,
    'logtostderr': False,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0',  
}

ytdl = youtube_dl.YoutubeDL(ytdl_format_options)

class YTBLSource(discord.PCMVolumeTransformer):
    def __init__(self, source, *, data, volume = 0.5):
        super().__init__(source, volume)
        self.data = data

        self.title = data.get('title')
        self.url = data.get('url')
    @classmethod
    async def from_url(cls, url, *, loop=None, stream=True):
        loop = loop or asyncio.get_event_loop()
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(url, download=not stream))

        if 'entries' in data:
            if not data['entries']:
                raise commands.CommandError(f'No playable results  found for: {url}')
            data = data['entries'][0]

        filename =data['url'] if stream else ytdl.prepare_filename(data)
        return cls(discord.FFmpegPCMAudio(filename, options='-vn'), data=data) 

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command()
    async def join(self, ctx, *, channel: discord.VoiceChannel):
        """Joins a voice channel"""

        if ctx.voice_client is not None:
            return await ctx.voice_client.move_to(channel)

        await channel.connect()

    @commands.command()
    async def stream(self, ctx, *, url):
        """Streams form a URL"""

        async with ctx.typing():
            player = await YTBLSource.from_url(url, loop=self.bot.loop, stream=True)
            ctx.voice_client.play(player, after=lambda e: print(f'Player error: {e}') if e else None)

        await ctx.send(f'Now playing: {player.title}')

    @commands.command()
    async def volume(self, ctx, volume: int):
        """Changes the player's volume"""

        if ctx.voice_client is None:
            return await ctx.send("Not connected to a voice channel.")
        
        ctx.voice_client.source.volume = volume / 100
        await ctx.send(f"Changed volume to {volume} ")

    
    @commands.command()
    async def stop(self, ctx):
        """Stops and disconnects the bot from voice"""

        await ctx.voice_client.disconnect()
    
    @stream.before_invoke
    async def ensure_voice(self, ctx):
        if ctx.voice_client is None:
            if ctx.author.voice:
                await ctx.author.voice.channel.connect()
            else:
                await ctx.send(f"You are not connected to a voice channnel")
                raise commands.CommandError("Author not connected to a voice channel.")
        elif ctx.voice_client.is_playing():
            ctx.voice_client.stop()



# The Bot Part 
load_dotenv()
token = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
intents.members =  True

bot = commands.Bot(command_prefix='!', intents=intents)

role = "GOAT"
ban_words = ["shit", "fuck", "fuck you", "idiot", "retarde"]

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
    for word in ban_words:
        if word in message.content.lower():
            try:
                await message.delete()
            except discord.NotFound:
                pass
            await message.channel.send(f"{message.author.mention} - mty7ch kho, zyir rohk")
            break
    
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

async def setup_hook():
    await bot.add_cog(Music(bot))

bot.setup_hook = setup_hook

bot.run(token, log_handler=handler, log_level=logging.DEBUG)