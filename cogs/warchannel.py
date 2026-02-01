import discord
from discord.ext import commands
from aiocsv import AsyncReader, AsyncWriter
from discord.utils import get
from pnw_api import execute_query
from helper import *
import config

class Warchannel(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_message(self, message):
        channel = message.channel
        if message.author.bot:
            return
        else:
            role = discord.utils.find(lambda r: r.name == 'B-Word Pass', message.guild.roles)
            if 'bingo' in message.content.lower() and role is not None and role not in message.author.roles:
                await channel.send('https://tenor.com/view/respect-my-authority-cartman-south-park-respect-me-im-in-charge-gif-22089203')

    @commands.command()
    async def war(self, ctx, targetid=None, ping1=None, ping2=None, ping3=None, ping4=None, ping5=None, ping6=None, ping7=None, ping8=None):
        targetid = await removelink(targetid)
        leader_role = discord.utils.find(lambda r: r.name == config.leadership_role_name, ctx.guild.roles)
        milcom_role = discord.utils.find(lambda r: r.name == config.milcom_role_name, ctx.guild.roles)
        if leader_role in ctx.author.roles or milcom_role in ctx.author.roles:
            ping1 = str(ping1).replace('!', '') if ping1 != None else None
            ping2 = str(ping2).replace('!', '') if ping2 != None else None
            ping3 = str(ping3).replace('!', '') if ping3 != None else None
            ping4 = str(ping4).replace('!', '') if ping4 != None else None
            ping5 = str(ping5).replace('!', '') if ping5 != None else None
            ping6 = str(ping6).replace('!', '') if ping6 != None else None
            ping7 = str(ping7).replace('!', '') if ping7 != None else None
            ping8 = str(ping8).replace('!', '') if ping8 != None else None
            if targetid is None:
                await ctx.send('Not enough arguments. Make sure you\'re doing !war [id].')
            elif not targetid.isnumeric():
                await ctx.send('Not a valid nation id.')
            else:
                botid = await ctx.guild.fetch_member(777408311376478229)
                overwrites = {
                    ctx.guild.default_role: discord.PermissionOverwrite(read_messages=False),
                    leader_role: discord.PermissionOverwrite(read_messages=True),
                    milcom_role: discord.PermissionOverwrite(read_messages=True),
                    botid: discord.PermissionOverwrite(read_messages=True)
                }
                ids_list_temp = [int(targetid)]
                if ping1 != None:
                    ids_list_temp.append(config.ids_ob[config.pings_ob.index(ping1)])
                    user = await ctx.guild.fetch_member(int(ping1[2:-1]))
                    overwrites[user] = discord.PermissionOverwrite(read_messages=True)
                if ping2 != None:
                    ids_list_temp.append(config.ids_ob[config.pings_ob.index(ping2)])
                    user = await ctx.guild.fetch_member(int(ping2[2:-1]))
                    overwrites[user] = discord.PermissionOverwrite(read_messages=True)
                if ping3 != None:
                    ids_list_temp.append(config.ids_ob[config.pings_ob.index(ping3)])
                    user = await ctx.guild.fetch_member(int(ping3[2:-1]))
                    overwrites[user] = discord.PermissionOverwrite(read_messages=True)
                if ping4 != None:
                    ids_list_temp.append(config.ids_ob[config.pings_ob.index(ping4)])
                    user = await ctx.guild.fetch_member(int(ping4[2:-1]))
                    overwrites[user] = discord.PermissionOverwrite(read_messages=True)
                if ping5 != None:
                    ids_list_temp.append(config.ids_ob[config.pings_ob.index(ping5)])
                    user = await ctx.guild.fetch_member(int(ping5[2:-1]))
                    overwrites[user] = discord.PermissionOverwrite(read_messages=True)
                if ping6 != None:
                    ids_list_temp.append(config.ids_ob[config.pings_ob.index(ping6)])
                    user = await ctx.guild.fetch_member(int(ping6[2:-1]))
                    overwrites[user] = discord.PermissionOverwrite(read_messages=True)
                if ping7 != None:
                    ids_list_temp.append(config.ids_ob[config.pings_ob.index(ping7)])
                    user = await ctx.guild.fetch_member(int(ping7[2:-1]))
                    overwrites[user] = discord.PermissionOverwrite(read_messages=True)
                if ping8 != None:
                    ids_list_temp.append(config.ids_ob[config.pings_ob.index(ping8)])
                    user = await ctx.guild.fetch_member(int(ping8[2:-1]))
                    overwrites[user] = discord.PermissionOverwrite(read_messages=True)
                args = 'id: {}'.format(targetid)
                userjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
                if return_val >= 2:
                    await ctx.send('Page loading failed, please try again...')
                elif return_val == 1 or len(userjson) == 0:
                    await ctx.send('Nation ID ' + str(targetid) + ' does not exist!')
                elif return_val == 0:
                    userjson = userjson[0]
                    nationname = userjson['nation_name']
                    category = get(ctx.guild.categories, id=config.war_category_id)
                    channel = await ctx.guild.create_text_channel(str(targetid) + '-' + nationname, overwrites=overwrites, category=category)
                    ids_list = []
                    [ids_list.append(str(x)) for x in ids_list_temp if x not in ids_list]
                    embed, inawar = await createwarembed(ids_list)
                    if embed == -1 and inawar == -1:
                        await channel.send('None of the nations here seem to exist!')
                        return
                    elif embed == -2 and inawar == -2:
                        await channel.send('API ded when refreshing war, feel free to try again with !updateall')
                        return
                    msg = await channel.send(embed=embed)
                    await msg.pin()
                    async with aiofiles.open('warchannels.csv', mode='a', newline='') as csvfile:
                        channels = AsyncWriter(csvfile, delimiter=',')
                        await channels.writerow([str(channel.id), str(msg.id), '/'.join(ids_list)])

    @commands.command()
    async def addwar(self, ctx, nationid=None):
        nationid = await removelink(nationid)
        leader_role = discord.utils.find(lambda r: r.name == config.leadership_role_name, ctx.guild.roles)
        milcom_role = discord.utils.find(lambda r: r.name == config.milcom_role_name, ctx.guild.roles)
        if leader_role in ctx.author.roles or milcom_role in ctx.author.roles:
            if nationid is None:
                await ctx.send('Not enough arguments. Make sure you\'re doing !addwar [id/link].')
            elif not nationid.isnumeric():
                await ctx.send('Not a valid nation id.')
            else:
                botid = await ctx.guild.fetch_member(777408311376478229)
                overwrites = {
                    ctx.guild.default_role: discord.PermissionOverwrite(read_messages=False),
                    leader_role: discord.PermissionOverwrite(read_messages=True),
                    milcom_role: discord.PermissionOverwrite(read_messages=True),
                    botid: discord.PermissionOverwrite(read_messages=True)
                }
                ids_list_temp = [int(nationid)]
                args = 'id: {}'.format(nationid)
                userjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
                if return_val >= 2:
                    await ctx.send('Page loading failed, please try again...')
                elif return_val == 1 or len(userjson) == 0:
                    await ctx.send('Nation ID ' + str(nationid) + ' does not exist!')
                elif return_val == 0:
                    userjson = userjson[0]
                    nationname = userjson['nation_name']
                    for war in userjson['wars']:
                        off_id = war['att_id']
                        def_id = war['def_id']
                        if str(off_id) == str(nationid):
                            ids_list_temp.append(int(def_id))
                        else:
                            ids_list_temp.append(int(off_id))
                    category = get(ctx.guild.categories, id=config.war_category_id)
                    channel = await ctx.guild.create_text_channel(str(nationid) + '-' + nationname + '-active-wars', overwrites=overwrites, category=category)
                    ids_list = []
                    [ids_list.append(str(x)) for x in ids_list_temp if x not in ids_list]
                    embed, inawar = await createwarembed(ids_list)
                    if embed == -1 and inawar == -1:
                        await channel.send('None of the nations here seem to exist!')
                        return
                    elif embed == -2 and inawar == -2:
                        await channel.send('API ded when refreshing war, feel free to try again with !updateall')
                        return
                    msg = await channel.send(embed=embed)
                    await msg.pin()
                    async with aiofiles.open('warchannels.csv', mode='a', newline='') as csvfile:
                        channels = AsyncWriter(csvfile, delimiter=',')
                        await channels.writerow([str(channel.id), str(msg.id), '/'.join(ids_list)])

    @commands.command()
    async def updateall(self, ctx):
        await updateallwarchannels(self.client)
        await ctx.send('All war channels updated.')

    @commands.command()
    async def add(self, ctx, ping1=None, nationid=None):
        nationid = await removelink(nationid)
        if ctx.channel.category_id == config.war_category_id:
            ping1 = str(ping1).replace('!', '')
            user = await ctx.guild.fetch_member(int(ping1[2:-1]))
            nationid = None
            if ping1 in config.pings_ob:
                nationid = config.ids_ob[config.pings_ob.index(ping1)]
            else:
                nationid = nationid
                if nationid is None or nationid == 'None':
                    await ctx.send('Please specify a valid nation ID.')
                    return
            rows = []
            found = False
            async with aiofiles.open('warchannels.csv', mode='r', newline='') as f:
                reader = AsyncReader(f, delimiter=',')
                async for row in reader:
                    if len(row) > 0:
                        if row[0] == str(ctx.channel.id):
                            row[2] = row[2] + '/' + str(nationid)
                            found = True
                        rows.append(row)
            async with aiofiles.open('warchannels.csv', mode='w', newline='') as f:
                writer = AsyncWriter(f, delimiter=',')
                await writer.writerows(rows)
            if found:
                await updatewarchannel(self.client, ctx.channel.id)
                await ctx.channel.set_permissions(user, read_messages=True)
                await ctx.send(user.name + ' added to war channel.')

    @commands.command()
    async def leave(self, ctx):
        if ctx.channel.category_id == config.war_category_id:
            ping = '<@' + str(ctx.author.id) + '>'
            nationid = config.ids_ob[config.pings_ob.index(ping)]
            rows = []
            found = False
            async with aiofiles.open('warchannels.csv', mode='r', newline='') as f:
                reader = AsyncReader(f, delimiter=',')
                async for row in reader:
                    if row[0] == str(ctx.channel.id):
                        row[2] = row[2].replace('/' + str(nationid), '')
                        found = True
                    rows.append(row)
            async with aiofiles.open('warchannels.csv', mode='w', newline='') as f:
                writer = AsyncWriter(f, delimiter=',')
                await writer.writerows(rows)
            if found:
                await updatewarchannel(self.client, ctx.channel.id)
                await ctx.channel.set_permissions(ctx.author, overwrite=None)

    @commands.command()
    async def close(self, ctx):
        leader_role = discord.utils.find(lambda r: r.name == config.leadership_role_name, ctx.guild.roles)
        milcom_role = discord.utils.find(lambda r: r.name == config.milcom_role_name, ctx.guild.roles)
        if leader_role in ctx.author.roles or milcom_role in ctx.author.roles:
            if ctx.channel.category_id == config.war_category_id:
                rows = []
                found = False
                async with aiofiles.open('warchannels.csv', mode='r', newline='') as f:
                    reader = AsyncReader(f, delimiter=',')
                    async for row in reader:
                        if row[0] != str(ctx.channel.id):
                            rows.append(row)
                        else:
                            found = True
                async with aiofiles.open('warchannels.csv', mode='w', newline='') as f:
                    writer = AsyncWriter(f, delimiter=',')
                    await writer.writerows(rows)
                if found:
                    await ctx.channel.delete()

def setup(client):
    client.add_cog(Warchannel(client))
