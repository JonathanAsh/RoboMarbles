import asyncio
import random

from twitchio.ext import commands

class DiceRoll(commands.Component):

    def __init__(self, bot):
        self.bot = bot
        self.dice_roll_group_id = None
        self.dice_queue = asyncio.Queue()
        self.last_roll = None
        self.load_ids()

    #------------------------------------------------------------------------------------------------------#
    
    ###-----------###
    ### LISTENERS ###
    ###-----------###

    # Listen for the channel point reward redemption and place roll in the queue
    @commands.Component.listener()
    async def event_custom_redemption_add(self, payload):
        if payload.reward.title == "Dice Roll":
            await self.dice_queue.put(payload.user.name)

    #------------------------------------------------------------------------------------------------------#
    
    ###---------###
    ### HELPERS ###
    ###---------###

    # Wait for the queue to have anything in it, then go ahead and roll it
    async def dice_worker(self):
        while True:
            username = await self.dice_queue.get()

            try:
                await self.roll_dice(username)
            finally:
                self.dice_queue.task_done()

    # Load worker
    async def component_load(self):
        self.dice_worker_task = asyncio.create_task(self.dice_worker())

    # Kill worker at the end
    async def component_teardown(self):
        if self.dice_worker_task:
            self.dice_worker_task.cancel()

            try:
                await self.dice_worker_task
            except asyncio.CancelledError:
                pass

    # Roll the dice and display on screen
    async def roll_dice(self, username):

        # Pre-roll the die to get the result for nat 1/20 detection capability
        roll_result = random.randint(1, 20)
        print(f"{username} rolled a {roll_result}!")
        url = f"https://dice.bee.ac/?shadows=0&resulthex=FFFFFF&resultbghex=00000000&resultsize=80&labelhex=FFFFFF&dicescale=1.2&d=1d20@{roll_result}&roll"

        # Check for double nat 20
        if self.last_roll == 20 and roll_result == 20:
            print("holy potatoes and beans")

        # Change the browser source url appropriately
        self.bot.obs_client.set_input_settings(
            "Dice Roll",
            {
                "url": url
            },
            True
        )
        
        # Show dice roll browser source + sound for 7.5 seconds, then hide again (plus delay to allow page to reset for queue)
        self.bot.obs_client.set_scene_item_enabled(
            "Overlay Scene",
            self.dice_roll_group_id,
            True
        )
        await asyncio.sleep(7.5)
        self.bot.obs_client.set_scene_item_enabled(
            "Overlay Scene",
            self.dice_roll_group_id,
            False
        )
        self.last_roll = roll_result
        await asyncio.sleep(2)

    # Get dice roll group to show/hide
    def load_ids(self):
        items = self.bot.obs_client.get_scene_item_list("Overlay Scene")
        for item in items.scene_items:
            if item["sourceName"] == "Dice Roll Group":
                self.dice_roll_group_id = item["sceneItemId"]