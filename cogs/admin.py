from discord.ext import commands

class Admin(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

    @commands.command()
    @commands.is_owner()
    async def quit(self, ctx):
        await ctx.bot.logout()

    @commands.command()
    @commands.is_owner()
    async def purge(self, ctx, limit):
        limit = int(limit)
        await ctx.channel.purge(limit=limit)
        await ctx.send('Literally 1984')

    @commands.command()
    @commands.is_owner()
    async def ratio(self, ctx, channelid, messageid):
        channel = self.client.get_channel(int(channelid))
        message = await channel.fetch_message(int(messageid))
        await message.add_reaction('👍')

    @commands.command()
    @commands.is_owner()
    async def speak(self, ctx, channelid, message):
        channel = self.client.get_channel(int(channelid))
        await channel.send(message)

    @commands.command()
    @commands.is_owner()
    async def leaveserver(self, ctx, serverid):
        await self.client.get_guild(int(serverid)).leave()

def setup(client):
    client.add_cog(Admin(client))
