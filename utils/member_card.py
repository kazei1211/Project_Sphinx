import discord
from discord import http
import os
import easy_pil
import random
import json

from utils.text_handler import TextHandler

class MemberCard:
    def __init__(self, bot):
        self.bot = bot
        self.name_font_size = 100
        self.name_pos_y = 765
        self.font_small = easy_pil.Font.poppins(size=70, variant="bold")
        self.font_smaller = easy_pil.Font.poppins(size=60, variant="bold")
        self.font_big = easy_pil.Font.poppins(size=100, variant="bold")
        self.name_font = easy_pil.Font.poppins(size=self.name_font_size, variant="bold")
        self.font_path = "./data/fonts/Poppins-Bold.ttf"
        self.name_box_start_x = 770
        self.box_width = 1920 - self.name_box_start_x
        self.image_path = "./data/images/welcome_images"
        self.member_banner_image = None
        self.date_pos_x = 1240
        self.themes = self.load_themes()
        self.interaction = discord.Interaction

    # Load the themes from the configuration file
    @staticmethod
    def load_themes():
        config_path = "./config/card_themes.json"
        if not os.path.exists(config_path):
            print(f"Theme configuration file not found at {config_path}.")
            return {}

        try:
            with open(config_path, "r") as f:
                themes = json.load(f)
                print("Themes loaded successfully.")
                return themes
        except json.JSONDecodeError as e:
            print(f"Error parsing theme configuration file: {e}")
            return {}

    # Get a random background image
    @staticmethod
    async def random_bg(image_path):
        images =  [image for image in os.listdir(image_path) if
                    image.endswith((".png", ".jpg", ".jpeg"))]
        if not images:
            print("No welcome images found!")
            return
        else:
            randomized_image = random.choice(images)
            print(f"Selected image: {randomized_image}")
            return randomized_image

    # Check the length of the member's name
    async def check_name_length(self, member: discord.Member):
        if 15 < len(member.name) <= 20:
            self.name_font_size = 70
            self.name_pos_y = 780
        elif len(member.name) > 20:
            self.name_font_size = 60
            self.name_pos_y = 790

    # Get the banner of the member
    async def get_banner(self, member: discord.Member, get_animated: bool = True, global_banner: bool = False):
        try:
            if global_banner:
                req2 = await self.bot.http.request(discord.http.Route("GET", "/guilds/{guild_id}/members/{member_id}", guild_id=member.guild.id, member_id=member.id))
                server_banner_id = req2.get("banner")

                if server_banner_id:
                    print(f"Server Banner ID: {server_banner_id}")
                    if get_animated:
                        is_animated = server_banner_id.startswith("a_")
                        extension = "gif" if is_animated else "png"
                        return f"https://cdn.discordapp.com/guilds/{member.guild.id}/users/{member.id}/banners/{server_banner_id}.{extension}?size=4096&ignore=true"
                    else:
                        return f"https://cdn.discordapp.com/guilds/{member.guild.id}/users/{member.id}/banners/{server_banner_id}.png?size=4096&ignore=true"
                else:
                    return None
            else:
                req = await self.bot.http.request(discord.http.Route("GET", "/users/{uid}", uid=member.id))
                banner_id = req.get("banner")
                if banner_id:
                    # Construct the banner URL
                    print(f"Banner ID: {banner_id}")
                    if get_animated:
                        # Determine the correct file extension
                        is_animated = banner_id.startswith("a_")  # Animated banners start with "a_"
                        extension = "gif" if is_animated else "png"
                        return f"https://cdn.discordapp.com/banners/{member.id}/{banner_id}.{extension}?size=2048"

                    else:
                        return f"https://cdn.discordapp.com/banners/{member.id}/{banner_id}.png?size=2048"
                else:
                    # No banner found
                    return None
        except Exception as e:
            print(f"Error fetching banner: {e}")
            return None

    # Return the new member card
    async def new_member_card(self, member: discord.Member):
        bg = await self.card_template(member, True)
        card = discord.File(fp=bg.image_bytes, filename=f"{member.id}_welcome.png")
        return card

    # Return the member card
    async def member_card(self, member: discord.Member):
        bg = await self.card_template(member)
        card = discord.File(fp=bg.image_bytes, filename=f"{member.id}_card.png")
        return card

    # Generate the card template
    async def card_template(self, member: discord.Member, is_new: bool = False, theme: str = "default", ):
        randomized_image = await self.random_bg(self.image_path)

        # Ensure the theme exists
        colors = self.themes.get(theme, self.themes.get("default", {}))

        if not colors:
            raise ValueError("No valid theme found in the configuration file.")

        # Background and shapes
        card_left_shape1 = [(0, 0), (0, 1080), (700, 1080), (600, 0)]
        card_left_shape2 = [(0, 0), (0, 1080), (750, 1080), (650, 0)]
        card_bottom_shape1 = [(0, 900), (0, 1080), (1920, 1080), (1920, 900)]
        card_bottom_shape2 = [(0, 720), (0, 1080), (1920, 1080), (1920, 720)]

        member_banner = await self.get_banner(member, False)
        if member_banner:
            try:
                self.member_banner_image = await easy_pil.load_image_async(member_banner)
                bg = easy_pil.Editor(self.member_banner_image).resize((1920, 1080), True)
            except Exception as e:
                print(f"Error loading banner image: {e}")
                bg = easy_pil.Editor(f"{self.image_path}/{randomized_image}").resize((1920, 1080), False)
        else:
            bg = easy_pil.Editor(f"{self.image_path}/{randomized_image}").resize((1920, 1080), False)

        member_avatar_image = await easy_pil.load_image_async(str(member.avatar.url))
        member_avatar = easy_pil.Editor(member_avatar_image).resize((350, 350), False).circle_image()

        await self.check_name_length(member)
        name_text_width = TextHandler.get_pil_text_width(f"{member.name}", self.name_font_size, self.font_path)
        name_pos_x = self.name_box_start_x + (self.box_width - name_text_width) / 2

        joined_date = member.joined_at.strftime("%B %d, %Y") if member.joined_at else "Unknown"
        date_text_width = TextHandler.get_pil_text_width(f"{joined_date}", 60, self.font_path)
        self.date_pos_x = 1920 - date_text_width - 30

        # Draw elements on the card
        bg.polygon(card_left_shape2, tuple(colors["left_shape2"]))
        bg.polygon(card_bottom_shape2, tuple(colors["bottom_shape2"]))
        bg.polygon(card_left_shape1, tuple(colors["left_shape1"]))
        bg.polygon(card_bottom_shape1, tuple(colors["bottom_shape1"]))
        bg.paste(member_avatar, (130, 335))
        bg.ellipse((130, 335), 350, 350, outline="black", stroke_width=10)
        if is_new:
            bg.text((70, 150), "Welcome", font=self.font_big, color=colors["text_color"])
        else:
            bg.text((70, 150), "Comrade", font=self.font_big, color=colors["text_color"])
        bg.text((name_pos_x, self.name_pos_y), f"{member.name}", font=self.name_font, color=colors["text_color"])
        bg.text((120, 780), f"Member #{member.guild.member_count}", font=self.font_smaller, color=colors["text_color"])
        bg.text((30, 960), "Member since: ", font=self.font_smaller, color=colors["highlight_color"])
        bg.text((self.date_pos_x, 960), f"{joined_date}", font=self.font_smaller, color=colors["highlight_color"])

        return bg
