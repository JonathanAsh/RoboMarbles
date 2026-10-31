import asyncio
import os
import aiohttp
import json
import shutil

from pathlib import Path
from dotenv import load_dotenv
from twitchio import eventsub
from twitchio.ext import commands
from datetime import datetime
import obsws_python as obs

from components.clapCommands import ClapCommands
from components.twitchPlays import TwitchPlays
from components.basicCommands import BasicCommands
from components.redemptionEvents import RedemptionEvents
from components.silentReadingTime import SilentReadingTime
from components.diceRoll import DiceRoll
from components.soundEffects import SoundEffects
from components.timer import Timer

load_dotenv()

TWITCH_CLIENT_ID = os.getenv("TWITCH_CLIENT_ID")
TWITCH_CLIENT_SECRET = os.getenv("TWITCH_CLIENT_SECRET")
TWITCH_BOT_ID = os.getenv("TWITCH_BOT_ID")
TWITCH_OWNER_ID = os.getenv("TWITCH_OWNER_ID")
OBS_HOST = os.getenv("OBS_HOST", "localhost")
OBS_PORT = int(os.getenv("OBS_PORT", "4455"))
OBS_PASSWORD = os.getenv("OBS_PASSWORD")

class Bot(commands.Bot):
    def __init__(self):
        super().__init__(
            client_id=TWITCH_CLIENT_ID,
            client_secret=TWITCH_CLIENT_SECRET,
            bot_id=TWITCH_BOT_ID,
            owner_id=TWITCH_OWNER_ID,
            prefix="!",
        )

        self.obs_client = obs.ReqClient(
            host=OBS_HOST,
            port=OBS_PORT,
            password=OBS_PASSWORD,
        )

    async def setup_hook(self) -> None:

        # Load list
        generate_emote_list()

        # Get ready for fetch requests
        self.http = aiohttp.ClientSession()

        # Load the managed user tokens from .tio.tokens.json
        await self.load_tokens()
        # # Call this instead if adding a new channel scope
        # await self.add_token(
        #     NEW_ACCESS_TOKEN,
        #     NEW_REFRESH_TOKEN
        # )

        # Make sure they're chill like that
        for token in self.tokens.values():
            print(f"Loaded token for user {token['user_id']}")

        # Load the commands from components
        await self.add_component(BasicCommands(self))
        await self.add_component(ClapCommands(self))
        await self.add_component(TwitchPlays(self))
        await self.add_component(RedemptionEvents(self))
        await self.add_component(SilentReadingTime(self))
        await self.add_component(DiceRoll(self))
        await self.add_component(SoundEffects(self))
        await self.add_component(Timer(self))

        # Watch every chat message
        await self.subscribe_websocket(
            payload=eventsub.ChatMessageSubscription(
                broadcaster_user_id=TWITCH_OWNER_ID,
                user_id=TWITCH_BOT_ID,
            )
        )

        # Watch every channel point redemption
        await self.subscribe_websocket(
            payload=eventsub.ChannelPointsRedeemAddSubscription(
                broadcaster_user_id=TWITCH_OWNER_ID,
            )
        )

    async def event_ready(self):
        cmds = "Registered commands:"
        for name in self.commands:
            cmds += " " + name
        print(cmds)

    async def event_message(self, payload):
        chatter = payload.chatter.name
        text = payload.text
        time = datetime.now().strftime("%H:%M:%S")
        
        # Log every chat message in console with timestamp
        print(f"[{time}] {chatter}: {text}")
        await self.process_commands(payload)

    async def close(self):
        await self.http.close()
        await super().close()

    #------------------------------------------------------------------------------------------------------#
    
    ###---------###
    ### HELPERS ###
    ###---------###

    def get_access_token(self, owner=False):
        user_id = TWITCH_OWNER_ID if owner else TWITCH_BOT_ID
        return self.tokens[str(user_id)]["token"]

    def get_refresh_token(self, owner=False):
        user_id = TWITCH_OWNER_ID if owner else TWITCH_BOT_ID
        return self.tokens[str(user_id)]["refresh"]

    def get_headers(self, owner=False):
        return {
            "Authorization": f"Bearer {self.get_access_token(owner)}",
            "Client-Id": TWITCH_CLIENT_ID,
        }

    # Query activity name on twitch to get ID for setting new activity
    async def get_game_id(self, activity_name: str):
        url = "https://api.twitch.tv/helix/games"

        params = {
            "name": activity_name,
        }

        async with self.http.get(
            url,
            headers=self.get_headers(owner=True),
            params=params,
        ) as response:
            if response.status != 200:
                print(await response.text())
                return None

            data = await response.json()
            if not data["data"]:
                return None
            return data["data"][0]["id"]

    # Fetch request for setting stream attributes (category, title)
    async def update_channel(self, **fields):
        url = "https://api.twitch.tv/helix/channels"

        params = {
            "broadcaster_id": TWITCH_OWNER_ID,
        }

        async with self.http.patch(
            url,
            headers=self.get_headers(owner=True),
            params=params,
            json=fields,
        ) as response:
            if response.status != 204:
                print(await response.text())

    # Delete specific message in chat
    async def delete_message(self, message_id: str):
        url = "https://api.twitch.tv/helix/moderation/chat"

        params = {
            "broadcaster_id": TWITCH_OWNER_ID,
            "moderator_id": TWITCH_BOT_ID,
            "message_id": message_id,
        }

        async with self.http.delete(
            url,
            headers=self.get_headers(),
            params=params,
        ) as response:
            if response.status != 204:
                print(await response.text())

    # Run ad break of specified time length
    async def run_ad_break(self, length: int):
        url = "https://api.twitch.tv/helix/channels/commercial"

        body = {
            "broadcaster_id": TWITCH_OWNER_ID,
            "length": length,
        }

        async with self.http.post(
            url,
            headers=self.get_headers(owner=True),
            json=body,
        ) as response:

            data = await response.json()

            if response.status != 200:
                print(f"Failed to start ad break ({response.status})")
                print(data)
                return None

            return data["data"][0]

    # Handle errors for failed commands gracefully
    async def event_command_error(self, payload):
        exception = payload.exception

        print(f"Command error: {type(exception).__name__}: {exception}")

    #------------------------------------------------------------------------------------------------------#
        
    ###--------###
    ### THINGS ###
    ###--------###

# Create list of file names based on whats in the emotes folder
# (used for DVD bouncing logo)
def generate_emote_list():
    # Original emotes
    emote_folder = Path(
        r"C:\Users\jonst\OneDrive\Pictures\twitch stream\emotes"
    )

    # Where the Browser Source can access them
    browser_emote_folder = Path(
        r"C:\Users\jonst\code\RoboMarbles\browser\dvd\emotes"
    )

    # Generated JS file
    output_file = Path(
        r"C:\Users\jonst\code\RoboMarbles\browser\dvd\emotes.js"
    )

    # Make sure the destination exists
    browser_emote_folder.mkdir(parents=True, exist_ok=True)

    # Find all PNGs in the original folder
    pngs = [
        file
        for file in emote_folder.iterdir()
        if file.is_file() and file.suffix.lower() == ".png"
    ]

    # Copy/update the PNGs
    for png in pngs:
        shutil.copy2(
            png,
            browser_emote_folder / png.name
        )

    # Generate paths for the Browser Source
    image_paths = [
        f"emotes/{png.name}"
        for png in pngs
    ]

    # Generate emotes.js
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("const images = ")
        json.dump(image_paths, f)
        f.write(";")

    print(f"Copied {len(pngs)} emotes and generated emote list.")

async def main():
    async with Bot() as bot:
        await bot.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nRobomarbles was arrested on the spot.\n")
