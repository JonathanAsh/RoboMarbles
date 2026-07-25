import aiohttp
import os

from dotenv import load_dotenv
from twitchio.ext import commands

load_dotenv()

TWITCH_OWNER_ID = os.getenv("TWITCH_OWNER_ID")
TWITCH_CLIENT_ID = os.getenv("TWITCH_CLIENT_ID")
TWITCH_OWNER_ACCESS_TOKEN = os.getenv("TWITCH_OWNER_ACCESS_TOKEN")

class BasicCommands(commands.Component):

    def __init__(self, bot):
        self.bot = bot
    
    #  ------------------------------------------------------------------------------------------------------#

    ###----------###
    ### COMMANDS ###
    ###----------###

    # Lists all available commands
    # Note: could i do this with the thing in bot.py which lists them?
    @commands.command(name="help")
    async def help_command(self, ctx):
        await ctx.send("Current commands: !emotes to list all emotes, !discord for a link to the discord, !controls to press my buttons")

    # Switch to Be Right Back screen if mod or me
    @commands.command(name="brb")
    @commands.is_moderator()
    async def brb_command(self, ctx):
        self.bot.obs_client.set_current_program_scene("Be Right Back")

    # Switch to Main View screen if mod or me
    @commands.command(name="game")
    @commands.is_moderator()
    async def game_command(self, ctx):
        self.bot.obs_client.set_current_program_scene("Main View")

    # Display all (7tv) emotes in one message
    @commands.command(name="emotes")
    async def emotes_command(self, ctx):
        await ctx.send("GIGACHAD NOOOO catJAM catKISS OMEGALUL donowall modCheck SUSSY KEKW LETSGO RAGEY Pog classic HUH WHAT ICANT LETHIMCOOK Nerd D: CAUGHT Jigglin YesYes Amogus hi happie AAAA NOTED veryCat Kissahomie Cinema MODS monkaS crunch POGGIES plink PauseChamp Sadge")
    
    # Posts link to the discord
    @commands.command(name="discord")
    async def discord_command(self, ctx):
        await ctx.send("https://discord.gg/4UaX9kJvd6")

    # Displays just the input control commands
    @commands.command(name="controls")
    async def controls_command(self, ctx):
        await ctx.send("!space to hit spacebar, !up/down/left/right for WASD, !click to left click")

    # Change stream activity
    @commands.command(name="activity")
    @commands.is_moderator()
    async def activity_command(self, ctx, *, activity_name: str):
        game_id = await self.get_game_id(activity_name)
        if game_id is None:
            await ctx.send(f'Could not find an activity called "{activity_name}".')
            return
        await self.update_channel(game_id=game_id)
        
    # Change stream title
    @commands.command(name="title")
    @commands.is_moderator()
    async def title_command(self, ctx, *, title: str):
        if len(title) > 140:
            ctx.send("Title is too long.")
            return
        await self.update_channel(title=title)


    #  ------------------------------------------------------------------------------------------------------#
    
    ###---------###
    ### HELPERS ###
    ###---------###

    # Fetch request for setting stream attributes (category, title)
    async def update_channel(self, **fields):
        url = "https://api.twitch.tv/helix/channels"

        headers = {
            "Authorization": f"Bearer {TWITCH_OWNER_ACCESS_TOKEN}",
            "Client-Id": TWITCH_CLIENT_ID,
            "Content-Type": "application/json",
        }

        params = {
            "broadcaster_id": TWITCH_OWNER_ID,
        }

        async with aiohttp.ClientSession() as session:
            async with session.patch(
                url,
                headers=headers,
                params=params,
                json=fields,
            ) as response:
                
                if response.status != 204:
                    print(await response.text())

    # Query activity name on twitch to get ID for setting new activity
    async def get_game_id(self, activity_name: str):
        url = "https://api.twitch.tv/helix/games"

        headers = {
            "Authorization": f"Bearer {TWITCH_OWNER_ACCESS_TOKEN}",
            "Client-Id": TWITCH_CLIENT_ID,
        }

        params = {
            "name": activity_name,
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(
                url,
                headers=headers,
                params=params,
            ) as response:

                if response.status != 200:
                    print(await response.text())
                    return None

                data = await response.json()
                if not data["data"]:
                    return None
                return data["data"][0]["id"]