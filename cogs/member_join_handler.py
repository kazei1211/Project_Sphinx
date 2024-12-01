import discord
from discord.ext import commands
import os
import easy_pil
import random
from utils.get_font_text_size import GetFontTextSize


class MemberJoinHandler(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        welcome_channel = member.guild.system_channel
        if not welcome_channel:
            print("No system channel set for this server.")
            return

        try:
            # Load welcome images
            images = [image for image in os.listdir("./data/images/welcome_images") if
                      image.endswith((".png", ".jpg", ".jpeg"))]
            if not images:
                print("No welcome images found!")
                return

            randomized_image = random.choice(images)
            print(f"Selected image: {randomized_image}")

            # Background and shapes
            card_left_shape1 = [(0, 0), (0, 1080), (700, 1080), (600, 0)]
            card_left_shape2 = [(0, 0), (0, 1080), (750, 1080), (650, 0)]
            card_bottom_shape1 = [(0, 900), (0, 1080), (1920, 1080), (1920, 900)]
            card_bottom_shape2 = [(0, 720), (0, 1080), (1920, 1080), (1920, 720)]

            bg = easy_pil.Editor(f"./data/images/welcome_images/{randomized_image}").resize((1920, 1080), False)
            member_avatar_image = await easy_pil.load_image_async(str(member.avatar.url))
            member_avatar = easy_pil.Editor(member_avatar_image).resize((350, 350), False).circle_image()

            # Fonts
            font_path = "./data/fonts/Poppins-Bold.ttf"
            name_font_size = 100
            name_pos_y = 765 #765
            font_small = easy_pil.Font.poppins(size=70, variant="bold")
            font_big = easy_pil.Font.poppins(size=100, variant="bold")

            if 15 < len(member.name) <= 20:
                name_font_size = 70
                name_pos_y = 780
            elif len(member.name) > 20:
                name_font_size = 60
                name_pos_y = 790
            name_font = easy_pil.Font.poppins(size=name_font_size, variant="bold")

            # Calculate text width of member.name and position for centering
            name_text_width = GetFontTextSize.get_pil_text_width(f"{member.name}!", name_font_size, font_path)
            name_box_start_x = 770
            box_width = 1920 - name_box_start_x
            name_pos_x = name_box_start_x + (box_width - name_text_width) / 2


            # Draw elements on the card
            bg.polygon(card_left_shape2, (242, 0, 0, 50))
            bg.polygon(card_bottom_shape2, (27, 196, 87))
            bg.polygon(card_left_shape1, (242, 234, 225))
            bg.polygon(card_bottom_shape1, (0, 0, 0))
            bg.paste(member_avatar, (130, 365))
            bg.ellipse((130, 365), 350, 350, outline="black", stroke_width=10)
            bg.text((70, 150), f"Welcome", font=font_big, color="black")
            bg.text((name_pos_x, name_pos_y), f"{member.name}!", font=name_font, color="black")
            bg.text((1200, 960), f"Member #{member.guild.member_count} >>>>>", font=font_small, color="white")

            # Send the card
            card = discord.File(fp=bg.image_bytes, filename=randomized_image)
            await welcome_channel.send(f"Welcome {member.name}!", file=card)
            print(f"{member} has joined the server!")
        except Exception as e:
            print(f"Error creating or sending the welcome card: {e}")


async def setup(bot):
    print('MemberJoinHandler cog is ready!')
    await bot.add_cog(MemberJoinHandler(bot))
