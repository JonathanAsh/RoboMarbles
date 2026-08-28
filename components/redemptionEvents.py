import random
import asyncio

from twitchio.ext import commands

class RedemptionEvents(commands.Component):

    def __init__(self, bot):
        self.bot = bot
        self.stimulation_count = 0
        self.stimulation_choices = {
            self.bouncing_dvd_id,
            [self.minecraft_border_id, self.minecraft_video_id],
            [self.family_guy_border_id, self.family_guy_video_id],
            [self.soap_border_id, self.soap_video_id],
            [self.subway_surfers_border_id, self.subway_surfers_video_id],
        }
        self.alert_parent_name = "Stimulation"
        self.load_ids()
    #------------------------------------------------------------------------------------------------------#
    
    ###-----------###
    ### LISTENERS ###
    ###-----------###

    # console log out all channel point redemptions
    @commands.Component.listener()
    async def event_custom_redemption_add(self, payload):
        print(f"{payload.user.name} redeemed {payload.reward.title}")

        # Also handle the stimulation thingies in here because i think it needs to have the same function name?
        action = payload.reward.title.lower()
        if action != "i require stimulation" and action != "i require calm":
            return

        if action == "i require stimulation":

            # Add one to stimulation count
            # Stimulation count is to create a buffer of additional redemptions, so if there are 10 redemptions, that will activate all 5 stimulation thingies, but you would need to redeem 6 "i require calm" things before they started to disappear again.
            self.stimulation_count += 1
            # choose a random set of video + border or the bouncing DVD logo

            # set them to be visible

            # set a timer for 30 mins to remove it (or if its chosen by the "i require calm" redemption)
        else:
            self.stimulation_count -= 1
            # choose a random set of active video + border or the bouncing DVD logo
            random.choice()

            # hide it

            # cancel the timer for it

        

    #------------------------------------------------------------------------------------------------------#

    ###---------###
    ### HELPERS ###
    ###---------###
    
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

    # Get IDs for stimulation items in OBS.
    # Careful not to move the distraction art around or it may mess things up.
    def load_ids(self):
        items = self.bot.obs_client.get_group_scene_item_list(self.alert_parent_name)
        for item in items.scene_items:
            if item["sourceName"] == "Bouncing DVD Logo":
                self.bouncing_dvd_id = item["sceneItemId"]
            elif item["sourceName"] == "Distraction Art Wide" and item["sceneItemIndex"] == 7:
                self.minecraft_border_id = item["sceneItemId"]
            elif item["sourceName"] == "MinecraftParkour":
                self.minecraft_video_id = item["sceneItemId"]
            elif item["sourceName"] == "Distraction Art Wide" and item["sceneItemIndex"] == 5:
                self.family_guy_border_id = item["sceneItemId"]
            elif item["sourceName"] == "FamilyGuy":
                self.family_guy_video_id = item["sceneItemId"]
            elif item["sourceName"] == "Distraction Art Tall" and item["sceneItemIndex"] == 3:
                self.soap_border_id = item["sceneItemId"]
            elif item["sourceName"] == "SoapCutting":
                self.soap_video_id = item["sceneItemId"]
            elif item["sourceName"] == "Distraction Art Tall" and item["sceneItemIndex"] == 1:
                self.subway_surfers_border_id = item["sceneItemId"]
            elif item["sourceName"] == "SubwaySurfers":
                self.subway_surfers_video_id = item["sceneItemId"]