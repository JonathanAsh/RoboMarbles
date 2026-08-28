import random
import asyncio

from twitchio.ext import commands

class RedemptionEvents(commands.Component):

    def __init__(self, bot):
        self.bot = bot
        self.stimulation_count = 0
        self.alert_parent_name = "Stimulation"
        self.bouncing_dvd_id = None
        self.minecraft_border_id = None
        self.minecraft_video_id = None
        self.family_guy_border_id = None
        self.family_guy_video_id = None
        self.soap_border_id = None
        self.soap_video_id = None
        self.subway_surfers_border_id = None
        self.subway_surfers_video_id = None
        self.active_stimulations = set()
        self.stimulation_timers = {}
        self.load_ids()

        # Each entry is one stimulation
        self.stimulation_choices = {
            self.bouncing_dvd_id,
            (self.minecraft_border_id, self.minecraft_video_id),
            (self.family_guy_border_id, self.family_guy_video_id),
            (self.soap_border_id, self.soap_video_id),
            (self.subway_surfers_border_id, self.subway_surfers_video_id),
        }

    #------------------------------------------------------------------------------------------------------#

    ###-----------###
    ### LISTENERS ###
    ###-----------###

    @commands.Component.listener()
    async def event_custom_redemption_add(self, payload):

        print(f"{payload.user.name} redeemed {payload.reward.title}")

        action = payload.reward.title.lower()

        if action == "i require stimulation":
            await self.add_stimulation()

        elif action == "i require calm":
            await self.remove_stimulation()

    #------------------------------------------------------------------------------------------------------#

    ###-------------------###
    ### STIMULATION LOGIC ###
    ###-------------------###

    async def add_stimulation(self):

        # Add to the count
        self.stimulation_count += 1
        print(f"Stimulation count: {self.stimulation_count}")

        # Don't activate more than the max
        if len(self.active_stimulations) >= 5:
            return

        # Pick something that isn't already active and add to active list
        available = self.stimulation_choices - self.active_stimulations
        if not available:
            return
        stimulation = random.choice(list(available))
        self.active_stimulations.add(stimulation)

        # Display stimulation
        self.show_stimulation(stimulation)

        # Start its 30 minute timer
        task = asyncio.create_task(
            self.stimulation_timeout(stimulation)
        )
        self.stimulation_timers[stimulation] = task

    async def remove_stimulation(self):

        # Don't let the count go negative
        if self.stimulation_count <= 0:
            return
        self.stimulation_count -= 1
        print(f"Stimulation count: {self.stimulation_count}")

        # If extra stimulations have been redeemed, keep them active
        if self.stimulation_count >= 5:
            return

        # Otherwise, hide one random active stimulation
        if self.active_stimulations:
            stimulation = random.choice(
                list(self.active_stimulations)
            )

            self.hide_stimulation(stimulation)
            self.active_stimulations.remove(stimulation)

            # Cancel its 30 min timer
            task = self.stimulation_timers.pop(stimulation, None)
            if task:
                task.cancel()

    async def stimulation_timeout(self, stimulation):
        try:
            await asyncio.sleep(30 * 60)

            # Timer has expired
            if stimulation in self.active_stimulations:

                print(f"Stimulation expired: {stimulation}")

                self.hide_stimulation(stimulation)
                self.active_stimulations.remove(stimulation)
                self.stimulation_timers.pop(stimulation, None)

                # One stimulation has effectively expired
                if self.stimulation_count > 0:
                    self.stimulation_count -= 1

        except asyncio.CancelledError:
            # Timer was cancelled because "I require calm" was redeemed
            pass

    #------------------------------------------------------------------------------------------------------#

    ###---------###
    ### HELPERS ###
    ###---------###

    def show_stimulation(self, stimulation):
        if isinstance(stimulation, tuple):
            # Border + video
            for item_id in stimulation:
                self.show_scene_item(item_id)
        else:
            # Bouncing DVD
            self.show_scene_item(stimulation)

    def hide_stimulation(self, stimulation):
        if isinstance(stimulation, tuple):
            # Border + video
            for item_id in stimulation:
                self.hide_scene_item(item_id)
        else:
            # Bouncing DVD
            self.hide_scene_item(stimulation)

    # Show item in OBS
    def show_scene_item(self, id):
        self.bot.obs_client.set_scene_item_enabled(
            self.alert_parent_name,
            id,
            True,
        )

    # Hide item in OBS
    def hide_scene_item(self, id):
        self.bot.obs_client.set_scene_item_enabled(
            self.alert_parent_name,
            id,
            False,
        )

    # Get IDs for stimulation items in OBS
    def load_ids(self):
        items = self.bot.obs_client.get_group_scene_item_list(self.alert_parent_name)
        for item in items.scene_items:
            if item["sourceName"] == "Bouncing DVD Logo":
                self.bouncing_dvd_id = item["sceneItemId"]
            elif (
                item["sourceName"] == "Distraction Art Wide"
                and item["sceneItemIndex"] == 7
            ):
                self.minecraft_border_id = item["sceneItemId"]
            elif item["sourceName"] == "MinecraftParkour":
                self.minecraft_video_id = item["sceneItemId"]
            elif (
                item["sourceName"] == "Distraction Art Wide"
                and item["sceneItemIndex"] == 5
            ):
                self.family_guy_border_id = item["sceneItemId"]
            elif item["sourceName"] == "FamilyGuy":
                self.family_guy_video_id = item["sceneItemId"]
            elif (
                item["sourceName"] == "Distraction Art Tall"
                and item["sceneItemIndex"] == 3
            ):
                self.soap_border_id = item["sceneItemId"]
            elif item["sourceName"] == "SoapCutting":
                self.soap_video_id = item["sceneItemId"]
            elif (
                item["sourceName"] == "Distraction Art Tall"
                and item["sceneItemIndex"] == 1
            ):
                self.subway_surfers_border_id = item["sceneItemId"]
            elif item["sourceName"] == "SubwaySurfers":
                self.subway_surfers_video_id = item["sceneItemId"]