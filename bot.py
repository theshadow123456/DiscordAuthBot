import discord
from discord.ext import commands
from discord import ui
import requests
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv('DISCORD_TOKEN')
GUILD_ID = int(os.getenv('GUILD_ID'))
VERIFIED_ROLE_ID = int(os.getenv('ROLE_ID'))
BOT_TOKEN = TOKEN
OWNER_ID = 1461432108118442048

OAUTH_URL = os.getenv('OAUTH_URL', 'https://your-app.koyeb.app/authorize')

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

API_ENDPOINT = 'https://discord.com/api/v10'

def is_owner():
    async def predicate(ctx):
        if ctx.author.id != OWNER_ID:
            await ctx.send("You are not authorized to use this command.", delete_after=3)
            return False
        return True
    return commands.check(predicate)

class AuthorizeButton(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @ui.button(label="Authorize", style=discord.ButtonStyle.green)
    async def auth_button(self, interaction: discord.Interaction, button: ui.Button):
        embed = discord.Embed(
            title="Server Authorization",
            description="Click the button below to authorize with Discord.",
            color=discord.Color.green()
        )
        embed.add_field(name="What happens?", value="You'll be verified shortly after you complete the verification process!", inline=False)
        
        view = discord.ui.View()
        view.add_item(discord.ui.Button(label="Authorize", url=OAUTH_URL, style=discord.ButtonStyle.green))
        
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

@bot.command()
@is_owner()
async def setup_auth(ctx):
    try:
        await ctx.message.delete()
    except:
        pass

    embed = discord.Embed(
        title="Server Authorization",
        description="**For any inquiries regarding verification dm the bot owner @theshadow03001.**\n\nClick the button below to get redirected to the verification prompt by discord.",
        color=discord.Color.gold()
    )
    
    embed.add_field(name="Instructions", value="1. Click the Verify button\n2. Scroll down until the 'Authorize' button appears\n3. Grant permission\n4. And now you're verified!", inline=False)
    
    embed.set_footer(text="Authorization does not grant access to your account. | Made by theshadow03001")
    
    await ctx.send(embed=embed, view=AuthorizeButton())

@bot.event
async def on_ready():
    print(f'{bot.user} is online and ready!')
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"Error syncing commands: {str(e)}")

bot.run(TOKEN)
