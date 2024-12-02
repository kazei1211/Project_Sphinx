import discord
from discord import http
import os
import easy_pil
import random
from datetime import datetime

from utils.get_font_text_size import GetFontTextSize

class MemberCardGenerator:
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

    async def check_name_length(self, member: discord.Member):
        if 15 < len(member.name) <= 20:
            self.name_font_size = 70
            self.name_pos_y = 780
        elif len(member.name) > 20:
            self.name_font_size = 60
            self.name_pos_y = 790

    async def get_banner(self, member: discord.Member, get_animated: bool = True):
        try:
            req = await self.bot.http.request(discord.http.Route("GET", "/users/{uid}", uid=member.id))
            banner_id = req.get("banner")
            if banner_id:
                # Construct the banner URL
                print(f"Banner ID: {banner_id}")
                if get_animated:
                    # Determine the correct file extension
                    is_animated = banner_id.startswith("a_")  # Animated banners start with "a_"
                    extension = "gif" if is_animated else "png"
                    return f"https://cdn.discordapp.com/banners/{member.id}/{banner_id}.{extension}?size=2048&ignore=true"
                else:
                    return f"https://cdn.discordapp.com/banners/{member.id}/{banner_id}.png?size=2048&ignore=true"
            else:
                # No banner found
                return None
        except Exception as e:
            print(f"Error fetching banner: {e}")
            return None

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

    async def card_template(self, member: discord.Member, is_new: bool = False):
        randomized_image = await self.random_bg(self.image_path)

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
                # Fallback to a default background
                bg = easy_pil.Editor(f"{self.image_path}/{randomized_image}").resize((1920, 1080), False)
        else:
            bg = easy_pil.Editor(f"{self.image_path}/{randomized_image}").resize((1920, 1080), False)

        member_avatar_image = await easy_pil.load_image_async(str(member.avatar.url))
        member_avatar = easy_pil.Editor(member_avatar_image).resize((350, 350), False).circle_image()

        await self.check_name_length(member)
        # Calculate text width of member.name and position for centering
        name_text_width = GetFontTextSize.get_pil_text_width(f"{member.name}!", self.name_font_size, self.font_path)
        name_pos_x = self.name_box_start_x + (self.box_width - name_text_width) / 2


        # Draw elements on the card
        bg.polygon(card_left_shape2, (242, 0, 0, 50))
        bg.polygon(card_bottom_shape2, (27, 196, 87))
        bg.polygon(card_left_shape1, (242, 234, 225))
        bg.polygon(card_bottom_shape1, (0, 0, 0))
        bg.paste(member_avatar, (130, 335))
        bg.ellipse((130, 335), 350, 350, outline="black", stroke_width=10)
        if is_new:
            bg.text((70, 150), f"Welcome", font=self.font_big, color="black")
        else:
            bg.text((70, 150), f"Comrade", font=self.font_big, color="black")
        # bg.text((70, 150), f"Welcome", font=self.font_big, color="black")
        bg.text((name_pos_x, self.name_pos_y), f"{member.name}", font=self.name_font, color="black")
        bg.text((120, 780), f"Member #{member.guild.member_count}", font=self.font_smaller, color="black")
        joined_date = member.joined_at.strftime("%B %d, %Y") if member.joined_at else "Unknown"
        bg.text((30, 960), f"Member since: ", font=self.font_smaller, color="white")
        bg.text((1240, 960), f"{joined_date}", font=self.font_smaller, color="white")

        return bg


    async def new_member_card(self, member: discord.Member):
        bg = await self.card_template(member, True)
        randomized_image = await self.random_bg(self.image_path)
        card = discord.File(fp=bg.image_bytes, filename=randomized_image)
        return card

    async def member_card(self, member: discord.Member):
        bg = await self.card_template(member)
        randomized_image = await self.random_bg(self.image_path)
        card = discord.File(fp=bg.image_bytes, filename=randomized_image)
        return card
