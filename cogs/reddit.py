import discord
from discord.ext import commands
from random import choice
import asyncpraw
from config.config import REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET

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
            print(f'Failed to initialize Reddit instance: {e}')

    @commands.Cog.listener()
    async def on_ready(self):
        print('Reddit cog is ready')

    @commands.command()
    async def meme(self, ctx):
        subreddit = await self.reddit.subreddit(sub_reddit)  # Use `await` here
        posts_list = []

        async for post in subreddit.hot(limit=30):
            # Check for valid posts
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


async def setup(bot):
    await bot.add_cog(Reddit(bot))
