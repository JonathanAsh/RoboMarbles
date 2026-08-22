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

        # Prevent the same person voting more than once
        voter = ctx.author.name.lower()
        if voter in self.voter_list:
            return

        # Record the vote
        self.voter_list.add(voter)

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
                f"Cheer vote registered - "
                f"{self.sound_count}/{self.cheering_sound_threshold} "
                f"cheer vote{'s' if self.sound_count != 1 else ''}."
            )
        else:
            await ctx.send(
                f"Boo vote registered! "
                f"{abs(self.sound_count)}/{abs(self.booing_sound_threshold)} "
                f"boo vote{'s' if abs(self.sound_count) != 1 else ''}."
            )

    async def play_sound(self, sound_name):
        print(f"Playing sound: {sound_name}")

        self.bot.obs_client.trigger_media_input_action(
            sound_name,
            "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_RESTART"
        )

    def reset_votes(self):
        self.sound_count = 0
        self.voter_list.clear()