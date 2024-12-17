import discord
from random import choice

class RandomRedditPostGetter:
    def __init__(self, bot, subreddit_name: str, filters=None):
        """
        Initialize the media fetcher.

        :param bot: Discord bot instance.
        :param subreddit_name: Subreddit to fetch media from.
        :param filters: Optional function to filter posts.
        """
        self.bot = bot
        self.subreddit_name = subreddit_name
        self.filters = filters

    async def fetch_and_send(self, interaction: discord.Interaction):
        """
        Fetch media from Reddit and send it as a response.

        :param interaction: Discord interaction instance.
        """
        # Get the Reddit cog
        reddit_cog = interaction.client.get_cog("Reddit")
        if not reddit_cog:
            await interaction.response.send_message("Reddit cog is not loaded. Please check your bot setup!")
            return

        # Get the Reddit instance from the cog
        reddit_instance = await reddit_cog.get_reddit_instance()
        if not reddit_instance:
            await interaction.response.send_message("Reddit API is not initialized. Please check your credentials!")
            return

        try:
            # Fetch subreddit
            subreddit = await reddit_instance.subreddit(self.subreddit_name)
            posts_list = []

            async for post in subreddit.hot(limit=30):
                # Apply optional filters
                if self.filters and not self.filters(post):
                    continue

                if (
                    not post.over_18  # Ensure the post is SFW
                    and post.author is not None
                    and any(post.url.endswith(ext) for ext in ['jpg', 'png', 'jpeg'])
                ):
                    posts_list.append((post.url, post.author.name))
                elif post.author is None:
                    posts_list.append((post.url, 'Unknown'))

            if posts_list:
                media = choice(posts_list)
                media_embed = discord.Embed(
                    title=f'Random Media from r/{self.subreddit_name}!',
                    color=discord.Color.random()
                )
                media_embed.set_author(name=f"Requested by {interaction.user.name}", icon_url=interaction.user.avatar)
                media_embed.set_image(url=media[0])
                media_embed.set_footer(text=f"Posted by u/{media[1]} on r/{self.subreddit_name}")
                await interaction.response.send_message(embed=media_embed)
            else:
                await interaction.response.send_message(f"No media found on r/{self.subreddit_name}!")

        except Exception as e:
            await interaction.response.send_message("An error occurred while fetching media. Please try again later!")
            print(f"Error fetching media: {e}")
