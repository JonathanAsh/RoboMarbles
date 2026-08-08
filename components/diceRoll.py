import asyncio

from twitchio.ext import commands

class DiceRoll(commands.Component):

    def __init__(self, bot):
        self.bot = bot
        self.dice_roll_group_id = None
        self.dice_running = False
        self.load_ids()

    @commands.Component.listener()
    async def event_custom_redemption_add(self, payload):
        if payload.reward.title == "Dice Roll":

            # If already running, skip (cheap enough, should be fine. Can make a queue later)
            if self.dice_running:
                return

            self.dice_running = True

            try:
                # Show dice roll for 6 seconds, then hide again
                self.bot.obs_client.set_scene_item_enabled(
                    "Overlay Scene",
                    self.dice_roll_group_id,
                    True
                )
                await asyncio.sleep(6)
                self.bot.obs_client.set_scene_item_enabled(
                    "Overlay Scene",
                    self.dice_roll_group_id,
                    False
                )
            finally:
                self.dice_running = False


    def load_ids(self):
        items = self.bot.obs_client.get_scene_item_list("Overlay Scene")
        for item in items.scene_items:
            if item["sourceName"] == "Dice Roll Group":
                self.dice_roll_group_id = item["sceneItemId"]