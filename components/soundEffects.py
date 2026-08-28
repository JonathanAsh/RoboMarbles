import asyncio

from twitchio.ext import commands

class SoundEffects(commands.Component):

    def __init__(self, bot):
        self.bot = bot
        self.sound_count = 0
        self.cheering_sound_threshold = 2
        self.booing_sound_threshold = -2
        self.sounds_list = {
            "cheer",
            "boo",
        }
        self.voter_list = set()
        self.vote_reset_task = None

    #------------------------------------------------------------------------------------------------------#
    
    ###----------###
    ### COMMANDS ###
    ###----------###

    # Vote for a sound effect to play
    @commands.command(name="sound")
    async def sound_effect_command(self, ctx, *, sound_name: str):

        sound_name = sound_name.lower().strip()

        # Invalid sound
        if sound_name not in self.sounds_list:
            await ctx.send(
                f'Unknown sound "{sound_name}". '
                f"Available sounds: cheer, boo."
            )
            return

        # Reset votes if stuck, mod/owner only
        if sound_name == "reset":
            if not ctx.author.is_mod and ctx.author.id != self.bot.owner_id:
                return
            self.reset_votes()
            await ctx.send("Sound effect votes have been reset.")
            return

        # Prevent the same person voting more than once
        voter = ctx.author.name.lower()
        if voter in self.voter_list:
            return

        # Record the vote
        self.voter_list.add(voter)

        # Set timer to auto reset after a minute of no voting
        if self.vote_reset_task:
            self.vote_reset_task.cancel()

        self.vote_reset_task = asyncio.create_task(
            self.reset_votes_after_timeout()
        )

        # Apply the vote
        if sound_name == "cheer":
            self.sound_count += 1
        else:
            self.sound_count -= 1

        # Check whether either sound has reached its threshold
        if self.sound_count >= self.cheering_sound_threshold:
            await self.play_sound("Cheering Sound")
            self.reset_votes()
            return

        if self.sound_count <= self.booing_sound_threshold:
            await self.play_sound("Booing Sound")
            self.reset_votes()
            return

        # Tell chat how many votes are needed
        if self.sound_count > 0:
            await ctx.send(
                f"Cheer vote registered: "
                f"{self.sound_count}/{self.cheering_sound_threshold} "
                f"cheer vote{'s' if self.sound_count != 1 else ''}."
            )
        else:
            await ctx.send(
                f"Boo vote registered: "
                f"{abs(self.sound_count)}/{abs(self.booing_sound_threshold)} "
                f"boo vote{'s' if abs(self.sound_count) != 1 else ''}."
            )

    #------------------------------------------------------------------------------------------------------#
    
    ###---------###
    ### HELPERS ###
    ###---------###

    async def reset_votes_after_timeout(self):
        await asyncio.sleep(60)

        self.sound_count = 0
        self.voter_list.clear()

        print("Sound effect votes reset after 60 seconds of inactivity.")

    async def play_sound(self, sound_name):
        print(f"Playing sound: {sound_name}")

        self.bot.obs_client.trigger_media_input_action(
            sound_name,
            "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_RESTART"
        )
    
    def reset_votes(self):
        self.sound_count = 0
        self.voter_list.clear()

        if self.vote_reset_task:
            self.vote_reset_task.cancel()
            self.vote_reset_task = None