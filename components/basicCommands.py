from twitchio.ext import commands

class BasicCommands(commands.Component):

    def __init__(self, bot):
        self.bot = bot
        self.timer_task = None
        self.timer_duration = 0

        self.timer_scene = "Main View"
        self.timer_group = "Chat Box"
        self.timer_source = "Timer Browser"
    
    #------------------------------------------------------------------------------------------------------#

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

    # Switch to Main View screen if mod or me
    @commands.command(name="cam")
    @commands.is_moderator()
    async def cam_command(self, ctx):
        self.bot.obs_client.set_current_program_scene("Fullscreen Webcam")

    # Display all (7tv) emotes in one message
    @commands.command(name="emotes")
    async def emotes_command(self, ctx):
        await ctx.send("GIGACHAD NOOOO catJAM catKISS OMEGALUL donowall modCheck SUSSY KEKW LETSGO RAGEY Pog classic HUH WHAT ICANT LETHIMCOOK Nerd D: CAUGHT Jigglin YesYes Amogus hi happie AAAA NOTED veryCat Kissahomie Cinema MODS monkaS crunch POGGIES plink PauseChamp Sadge marble98Cowboy marble98Mad marble98Sad marble98Heart marble98Salute cow milk spooky scary Skeleton Ghost")
    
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
        game_id = await self.bot.get_game_id(activity_name)
        if game_id is None:
            await ctx.send(f'Could not find an activity called "{activity_name}".')
            return
        await self.bot.update_channel(game_id=game_id)
        
    # Change stream title
    @commands.command(name="title")
    @commands.is_moderator()
    async def title_command(self, ctx, *, title: str):
        if len(title) > 140:
            ctx.send("Title is too long.")
            return
        await self.bot.update_channel(title=title)

    # Run ads
    @commands.command(name="ad")
    @commands.is_moderator()
    async def ad_command(self, ctx: commands.Context, length: int = 30):

        valid_lengths = (30, 60, 90, 120, 150, 180)

        if length not in valid_lengths:
            await ctx.send(f"Ad length must be one of: {', '.join(map(str, valid_lengths))}")
            return

        result = await self.bot.run_ad_break(length)

        if result is None:
            print("Couldn't start an ad break. Maybe one already running?")
            return

        await ctx.send(f"📺 Starting a {result['length']}-second ad break.")

    #------------------------------------------------------------------------------------------------------#
    
    ###-----------###
    ### TEMPORARY ###
    ###-----------###
    
    # Posts a link to the Charity listed
    @commands.command(name="charity")
    async def donate_command(self, ctx):
      await ctx.send("Donate via Twitch, I will convert everything afterwards and donate it all rounded up to the nearest NZD$15 to https://www.animalsanctuary.co.nz/donate to support animals!")
    
    # Posts link for donation stream
    @commands.command(name="donate")
    async def donate_command(self, ctx):
      await ctx.send("Donate via Twitch, I will convert everything afterwards and donate it all rounded up to the nearest NZD$15 to https://www.animalsanctuary.co.nz/donate to support animals!")
    
    # # Posts incentives for donation stream
    # @commands.command(name="incentives")
    # async def incentives_command(self, ctx):
    #     await ctx.send(f"Incentives are as follows: "
    #                    f"Every dollar donated = 1 pushup, "
    #                    f"USD$25 = Themed Duckbert drawing, "
    #                    f"USD$200 total = Future Spooky Stream, "
    #                    f"and the Top Donator gets Executive Producer rights for a stream!"
    #     )
