import asyncio

from twitchio.ext import commands

class Timer(commands.Component):

    def __init__(self, bot):
        self.bot = bot
        self.timer_task = None
        self.timer_duration = 0

        self.timer_group = "Chat Box"
        self.timer_source = "Timer Widget"
        self.timer_alarm_sound = "Timer Alarm"
        self.timer_art_id = None
        self.timer_widget_id = None

        self.load_ids()

    #------------------------------------------------------------------------------------------------------#

    ###----------###
    ### COMMANDS ###
    ###----------###
    
    # Activates a timer to appear over top of the chatbox, temporarily.
    # Takes one argument in seconds to set the timer duration.
    @commands.command(name="timer")
    @commands.is_moderator()
    async def timer_command(self, ctx, *, time: int):

        if time <= 0:
            await ctx.send("Timer duration must be greater than zero.")
            return

        if time > 90 * 60:
            await ctx.send("Timer duration cannot exceed 1.5 hours.")
            return

        # Cancel existing timer, if there is one
        if self.timer_task and not self.timer_task.done():
            self.timer_task.cancel()

        self.timer_duration = time

        # Update browser source URL
        self.bot.obs_client.set_input_settings(
            self.timer_source,
            {
                "url": f"file:///C:/Users/jonst/code/RoboMarbles/browser/timer/timer.html?duration={self.timer_duration}"
            },
            True
        )

        # Show timer
        self.show_scene_item(self.timer_art_id)
        self.show_scene_item(self.timer_widget_id)

        # Start countdown task
        self.timer_task = asyncio.create_task(
            self.run_timer(self.timer_duration)
        )

        translated_time = round(time / 60, 2) if time < 60 else round(time / 60)
        await ctx.send(f"Timer started for {translated_time} minutes!")


    #------------------------------------------------------------------------------------------------------#

    ###---------###
    ### HELPERS ###
    ###---------###
    
    async def run_timer(self, duration):
        try:
            await asyncio.sleep(duration)

            # Play alarm beeping
            self.bot.obs_client.trigger_media_input_action(
                self.timer_alarm_sound,
                "OBS_WEBSOCKET_MEDIA_INPUT_ACTION_RESTART"
            )

            # Allow sound to finish
            await asyncio.sleep(3)

            # Hide timer
            self.hide_scene_item(self.timer_art_id)
            self.hide_scene_item(self.timer_widget_id)

            print("Timer finished.")

        except asyncio.CancelledError:
            # Previous timer was replaced, so hide current one to be replaced
            self.bot.obs_client.set_scene_item_enabled(
                self.timer_group,
                self.timer_widget_id,
                False
            )

            raise

    # Shortens command to show item in OBS
    def show_scene_item(self, id):
        self.bot.obs_client.set_scene_item_enabled(
            self.timer_group,
            id,
            True,
        )

    # Shortens command to hide item in OBS
    def hide_scene_item(self, id):
        self.bot.obs_client.set_scene_item_enabled(
            self.timer_group,
            id,
            False,
        )

    def load_ids(self):
        items = self.bot.obs_client.get_group_scene_item_list(self.timer_group)
        for item in items.scene_items:
            if item["sourceName"] == "Timer Art":
                self.timer_art_id = item["sceneItemId"]
            elif item["sourceName"] == "Timer Widget":
                self.timer_widget_id = item["sceneItemId"]