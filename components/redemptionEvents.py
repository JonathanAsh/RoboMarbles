from twitchio.ext import commands

class RedemptionEvents(commands.Component):

    def __init__(self, bot):
        self.bot = bot

    # console log out all channel point redemptions
    @commands.Component.listener()
    async def event_custom_redemption_add(self, payload):
        print(f"{payload.user.name} redeemed {payload.reward.title}")

    # TODO: add DVD bouncing logo and stimulation thingies in here