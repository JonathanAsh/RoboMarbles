import asyncio
import time
import random

from twitchio.ext import commands

class SilentReadingTime(commands.Component):

    def __init__(self, bot):
        self.bot = bot
        self.alert_parent_name = "Silent Reading Time"
        self.alert_1_id = None
        self.alert_2_id = None
        self.alert_3_id = None
        self.alert_4_id = None
        self.alert_5_id = None
        self.alert_6_id = None
        self.alert_7_id = None
        self.alert_8_id = None
        self.classical_sound_1_id = None
        self.classical_sound_2_id = None
        self.classical_sound_3_id = None
        self.timer_art_id = None
        self.timer_widget_id = None
        self.librarian_mode_timer = 0
        self.current_track = None
        self.load_ids()

    LIBRARIAN_MODE_MAX_TIME = 300 # 5 minute timer for silent reading
    EMOTES = [
        "marble98Shh",
        "marble98LOL",
        "marble98Trash",
        "marble98Explorer",
        "marble98Scary",
    ]
    SHUSH_MESSAGES = [
        "has been successfully shushed.",
        "has received a stern look from the librarian.",
        "has been escorted to the quiet reading corner.",
        "has been relocated to the children's section as they cannot behave.",
    ]

    #------------------------------------------------------------------------------------------------------#

    ###-----------###
    ### LISTENERS ###
    ###-----------###

    @commands.Component.listener()
    async def event_custom_redemption_add(self, payload):
        if payload.reward.title == "Silent Reading Time":

            # Show all alert boxes with varying delays between, then hide them in a similar fashion but backwards
            await self.show_all_alert_boxes()
            await asyncio.sleep(3.5)
            await self.hide_all_alert_boxes()

            # Give ten second warning
            await payload.respond('in ten seconds, all uses of capital letters will be punished until silent reading time is over.')
            await asyncio.sleep(10)

            # Activate librarian mode
            self.librarian_mode_timer = time.time() + self.LIBRARIAN_MODE_MAX_TIME
            self.play_classical_music()

    @commands.Component.listener()
    async def event_message(self, message):
        # Ignore the bot and me
        if message.chatter.id == self.bot.bot_id or message.chatter.broadcaster:
            return

        # Check timer
        if time.time() > self.librarian_mode_timer:
            return

        # Exclude only channel emotes (for subs and mods only?), aka those with the prefix "marble98" in them
        text = message.text

        for emote in self.EMOTES:
            text = text.replace(emote, "")

        # Delete message if any capitals and scold
        if text != text.lower():
            await self.bot.delete_message(message.id)
            await message.respond(f"{message.chatter.name.lower()} {random.choice(self.SHUSH_MESSAGES)} please respect silent reading time. crunch")

    #------------------------------------------------------------------------------------------------------#

    ###---------###
    ### HELPERS ###
    ###---------###

    # Shows scene item and triggers sound at same time
    def show_alert_box(self, id):
        self.show_scene_item(id)
        
        self.bot.obs_client.trigger_media_input_action(
            "SRT-alert-sound",
            "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_RESTART"
        )

    # Specific timing for alert boxes to appear
    async def show_all_alert_boxes(self):
        self.show_alert_box(self.alert_1_id)
        await asyncio.sleep(3)
        self.show_alert_box(self.alert_2_id)
        await asyncio.sleep(2)
        self.show_alert_box(self.alert_3_id)
        await asyncio.sleep(1.5)
        self.show_alert_box(self.alert_4_id)
        await asyncio.sleep(1.5)
        self.show_alert_box(self.alert_5_id)
        await asyncio.sleep(2)
        self.show_alert_box(self.alert_6_id)
        await asyncio.sleep(1)
        self.show_alert_box(self.alert_7_id)
        await asyncio.sleep(0.5)
        self.show_alert_box(self.alert_8_id)

    # Specific timing for alert boxes to hide
    async def hide_all_alert_boxes(self):
        self.hide_scene_item(self.alert_8_id)
        await asyncio.sleep(0.8)
        self.hide_scene_item(self.alert_7_id)
        await asyncio.sleep(0.4)
        self.hide_scene_item(self.alert_6_id)
        await asyncio.sleep(0.2)
        self.hide_scene_item(self.alert_5_id)
        await asyncio.sleep(0.2)
        self.hide_scene_item(self.alert_4_id)
        await asyncio.sleep(0.1)
        self.hide_scene_item(self.alert_3_id)
        await asyncio.sleep(0.1)
        self.hide_scene_item(self.alert_2_id)
        await asyncio.sleep(0.1)
        self.hide_scene_item(self.alert_1_id)

    # Play one of three tracks in the background during SRT
    # Show timer widget + art (not grouped because already in a group)
    # Hide stimulation stuff for the time
    # Set timer to turn off in 5 mins
    def play_classical_music(self):
        self.current_track = random.choice([self.classical_sound_1_id, self.classical_sound_2_id, self.classical_sound_3_id])

        self.show_scene_item(self.current_track)
        self.show_scene_item(self.timer_art_id)

        # Make sure timer runs for 5 minutes
        self.bot.obs_client.set_input_settings(
            self.timer_widget_id,
            {
                "url": f"file:///C:/Users/jonst/code/RoboMarbles/browser/timer/timer.html?duration=300"
            },
            True
        )
        self.show_scene_item(self.timer_widget_id)

        self.hide_scene_item(self.stimulation_id)

        asyncio.create_task(self.stop_music_after(self.LIBRARIAN_MODE_MAX_TIME))

    # Stop music (by hiding source) once the timer finishes
    async def stop_music_after(self, seconds):
        await asyncio.sleep(seconds)

        if self.current_track is not None:
            self.hide_scene_item(self.current_track)
            self.current_track = None

        # Hide Timer after 3 seconds
        await asyncio.sleep(3)
        self.hide_scene_item(self.timer_art_id)
        self.hide_scene_item(self.timer_widget_id)
        self.show_scene_item(self.stimulation_id)

    # Shortens command to show item in OBS
    def show_scene_item(self, id):
        self.bot.obs_client.set_scene_item_enabled(
            self.alert_parent_name,
            id,
            True,
        )

    # Shortens command to hide item in OBS
    def hide_scene_item(self, id):
        self.bot.obs_client.set_scene_item_enabled(
            self.alert_parent_name,
            id,
            False,
        )

    def load_ids(self):
        items = self.bot.obs_client.get_group_scene_item_list(self.alert_parent_name)
        for item in items.scene_items:
            if item["sourceName"] == "SRT-alert-1":
                self.alert_1_id = item["sceneItemId"]
            elif item["sourceName"] == "SRT-alert-2":
                self.alert_2_id = item["sceneItemId"]
            elif item["sourceName"] == "SRT-alert-3":
                self.alert_3_id = item["sceneItemId"]
            elif item["sourceName"] == "SRT-alert-4":
                self.alert_4_id = item["sceneItemId"]
            elif item["sourceName"] == "SRT-alert-5":
                self.alert_5_id = item["sceneItemId"]
            elif item["sourceName"] == "SRT-alert-6":
                self.alert_6_id = item["sceneItemId"]
            elif item["sourceName"] == "SRT-alert-7":
                self.alert_7_id = item["sceneItemId"]
            elif item["sourceName"] == "SRT-alert-8":
                self.alert_8_id = item["sceneItemId"]
            elif item["sourceName"] == "Classical-sound-1":
                self.classical_sound_1_id = item["sceneItemId"]
            elif item["sourceName"] == "Classical-sound-2":
                self.classical_sound_2_id = item["sceneItemId"]
            elif item["sourceName"] == "Classical-sound-3":
                self.classical_sound_3_id = item["sceneItemId"]
            elif item["sourceName"] == "SRT-timer-art":
                self.timer_art_id = item["sceneItemId"]
            elif item["sourceName"] == "Timer Widget":
                self.timer_widget_id = item["sceneItemId"]

        items = self.bot.obs_client.get_scene_item_list("Overlay Scene")
        for item in items.scene_items:
            if item["sourceName"] == "Stimulation":
                self.stimulation_id = item["sceneItemId"]
