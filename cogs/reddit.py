import discord
from discord.ext import commands
from random import choice
import asyncpraw
from utils.config import REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET

sub_reddit = 'memes'

class Reddit(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # Initialize asyncpraw Reddit instance
        try:
            self.reddit = asyncpraw.Reddit(
                client_id=REDDIT_CLIENT_ID,
                client_secret=REDDIT_CLIENT_SECRET,
                user_agent='script:RandomMeme:v1.0 (by /u/Wild-Mouse6935)'
            )
        except Exception as e:
            self.reddit = None
            print(f'Failed to initialize Reddit instance: {e}')

    @commands.command()
    async def meme(self, ctx):
        # Check if Reddit is initialized
        if not self.reddit:
            await ctx.send("Reddit API is not initialized. Please check your credentials!")
            return

        try:
            subreddit = await self.reddit.subreddit(sub_reddit)
            posts_list = []

            # Collecting posts from subreddit
            async for post in subreddit.hot(limit=30):
                if (
                    not post.over_18
                    and post.author is not None
                    and any(post.url.endswith(ext) for ext in ['jpg', 'png', 'jpeg'])
                ):
                    posts_list.append((post.url, post.author.name))
                elif post.author is None:  # Handle unknown authors
                    posts_list.append((post.url, 'Unknown'))

            if posts_list:
                # Pick a random meme
                meme = choice(posts_list)
                meme_embed = discord.Embed(
                    title=f'Random Meme For You!',
                    color=discord.Color.random()
                )
                meme_embed.set_author(name=f"Requested by {ctx.author.name}", icon_url=ctx.author.avatar)
                meme_embed.set_image(url=meme[0])
                meme_embed.set_footer(text=f"Posted by u/{meme[1]} on r/{sub_reddit}")
                await ctx.send(embed=meme_embed)
            else:
                await ctx.send('No memes found!')

        except Exception as e:
            await ctx.send("An error occurred while fetching memes. Please try again later!")
            print(f"Error fetching memes: {e}")

    async def cog_unload(self):
        if self.reddit:
            await self.reddit.close()
        print('Reddit cog unloaded!')

async def setup(bot):
    print('Reddit cog is ready!')
    await bot.add_cog(Reddit(bot))
