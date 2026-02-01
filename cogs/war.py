import discord
from discord.ext import commands
import csv
from pnw_api import execute_query
from helper import *
import config

class War(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

    # ID ping score nation openwars mintanks minplanes minships mininfra cities
    @commands.command()
    async def register(self, ctx, nationid=None, mention=None):
        nationid = await removelink(nationid)
        if nationid is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !register [id].')
        else:
            if nationid.isnumeric():
                with open('users.csv', mode='r', newline='') as csvfile:
                    for line in csv.reader(csvfile, delimiter=','):
                        if len(line) > 0 and int(line[0]) == int(nationid):
                            await ctx.send('Your nation is already registered!')
                            return
                with open('users.csv', mode='a', newline='') as csvfile:
                    args = 'id: {}'.format(nationid)
                    nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
                    if return_val >= 2:
                        await ctx.send('Page loading failed, please try again...')
                    elif return_val == 1 or len(nationsjson) == 0:
                        await ctx.send('Not a valid nation id.')
                    elif return_val == 0:
                        nationjson = nationsjson[0]
                        cities = nationjson['num_cities']
                        score = nationjson['score']
                        nation = nationjson['nation_name']
                        if mention != None and ctx.author.mention.replace('!', '') == f'<@{config.my_ping_id}>':
                            mention = mention.replace('!', '')
                            towrite = [nationid, mention, str(score), nation, 0, 0, 0, 0, 0, cities]
                            writer = csv.writer(csvfile)
                            writer.writerow(towrite)
                            await ctx.send(mention + ', your nation ' + nation + ' with score ' + str(score) + ' was added.')
                        else:
                            towrite = [nationid, ctx.author.mention.replace('!', ''), str(score), nation, 0, 0, 0, 0, 0, cities]
                            writer = csv.writer(csvfile)
                            writer.writerow(towrite)
                            await ctx.send(ctx.author.mention.replace('!', '') + ', your nation ' + nation + ' with score ' + str(score) + ' was added.')
            else:
                await ctx.send('Not a valid nation id.')

    @commands.command()
    async def registered(self, ctx):
        embed = discord.Embed(
            title = 'List of Registered Nations',
            color = discord.Color.green())
        numread = 0
        outputted = False
        with open('users.csv', mode='r', newline='') as csvfile:
            for line in csv.reader(csvfile, delimiter=','):
                if len(line) == 0:
                    continue
                numread += 1
                link = 'https://politicsandwar.com/nation/id=' + line[0]
                user_score = line[2]
                user_nation = line[3]
                cities = line[9]
                embed.add_field(name=user_nation + ': ' + link, value='Score: ' + user_score + ', cities: ' + cities, inline=False)
                if numread == 20:
                    outputted = True
                    await ctx.send(embed = embed)
                    embed = discord.Embed(
                        title = 'List of Registered Nations (cont.)',
                        color = discord.Color.green())
                    numread = 0
        if numread != 0:
            await ctx.send(embed=embed)
        elif not outputted:
            await ctx.send('No registered nations!')

    @commands.command()
    async def unregister(self, ctx, mention=None):
        removed = False
        if mention != None:
            mention = mention.replace('!', '')
        lines_keep = []
        with open('users.csv', mode='r', newline='') as csvfile:
            for line in csv.reader(csvfile, delimiter=','):
                if len(line) == 0:
                    continue
                if mention is not None and ctx.author.mention.replace('!', '') == f'<@{config.my_ping_id}>' and mention == line[1]:
                    await ctx.send(mention + ' has been removed from the list.')
                    removed = True
                elif mention is None and ctx.author.mention.replace('!', '') == line[1]:
                    await ctx.send('You\'ve been removed from the list.')
                    removed = True
                else:
                    lines_keep.append(line)
        with open('users.csv', mode='w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerows(lines_keep)
        if not removed:
            await ctx.send('Already not registered or no permission to unregister!')

    @commands.command()
    async def minreqs(self, ctx, min_tanks=None, min_planes=None, min_ships=None, min_infra=None):
        if min_tanks is None:
            min_tanks = 0
        if min_planes is None:
            min_planes = 0
        if min_ships is None:
            min_ships = 0
        if min_infra is None:
            min_infra = 0
        new_lines = []
        replaced = False
        if str(min_tanks).isnumeric() and str(min_planes).isnumeric() and str(min_ships).isnumeric() and str(min_infra).isnumeric():
            with open('users.csv', mode='r', newline='') as csvfile:
                for line in csv.reader(csvfile, delimiter=','):
                    if len(line) == 0:
                        continue
                    if ctx.author.mention.replace('!', '') == line[1]:
                        replaced = True
                        new_line = line
                        new_line[5] = str(min_tanks)
                        new_line[6] = str(min_planes)
                        new_line[7] = str(min_ships)
                        new_line[8] = str(min_infra)
                        new_lines.append(new_line)
                        await ctx.send('You will only get pings for targets with at least ' + str(min_tanks) + ' tanks, ' + str(min_planes) + ' planes, or ' + str(min_ships) + ' ships, plus ' + str(min_infra) + ' infra per city.')
                    else:
                        new_lines.append(line)
            with open('users.csv', mode='w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerows(new_lines)
            if not replaced:
                await ctx.send('You\'re not currently registered, nothing was changed. To register, please use !register [nationid].')
        else:
            await ctx.send('Command entered incorrectly. Make sure you\'re doing !minreqs (mintanks) (minplanes) (minships) (mininfra).')

    @commands.command()
    async def beigemonitor(self, ctx, command=None, nationid=None):
        command = await removelink(command)
        nationid = await removelink(nationid)
        if command is None or nationid is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !beigemonitor [add/remove] [id].')
        else:
            if command == 'add':
                if nationid.isnumeric():
                    file = open('beigemonitor.txt', 'a')
                    with open('beigemonitor.txt') as f:
                        inFile = False
                        lines = f.readlines()
                        for line in lines:
                            info = line.split('\t')
                            user_id = info[0].strip()
                            if nationid == user_id and ctx.author.mention == info[1].strip():
                                inFile = True
                        if inFile:
                            await ctx.send('You are already monitoring this nation!')
                        else:
                            args = 'id: {}'.format(nationid)
                            nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
                            if return_val >= 2:
                                await ctx.send('Page loading failed, please try again...')
                            elif return_val == 1 or len(nationsjson) == 0:
                                await ctx.send('Not a valid nation id.')
                            elif return_val == 0:
                                nationjson = nationsjson[0]
                                color = nationjson['color']
                                score = nationjson['score']
                                nation = nationjson['nation_name']
                                if color != 'beige':
                                    await ctx.send('Nation is already out of beige!')
                                else:
                                    file.write(nationid + '\t' + ctx.author.mention + '\t' + str(score) + '\t' + nation + '\n')
                                    await ctx.send(ctx.author.mention + ', ' + nation + ' with score ' + str(score) + ' is now being monitored.')
                else:
                    await ctx.send('Not a valid nation id.')
            elif command == 'remove':
                with open('beigemonitor.txt') as f:
                    lines = f.readlines()
                    f.seek(0)
                    if nationid in f.read():
                        file = open('beigemonitor.txt', 'w')
                        for line in lines:
                            if not (nationid in line.strip('\n') and ctx.author.mention in line.strip('\n')):
                                file.write(line)
                        await ctx.send('Nation has been removed from the list.')
                    else:
                        await ctx.send('Nation is already not being monitored.')
            else:
                await ctx.send('Not enough arguments. Make sure you\'re doing !beigemonitor [add/remove] [id].')

    @commands.command()
    async def beigemonitored(self, ctx):
        embed = discord.Embed(
            title = 'List of Monitored Beiged Nations',
            color = discord.Color.green())
        file = open('beigemonitor.txt', 'r')
        lines = file.readlines()
        for line in lines:
            info_arr = line.split('\t')
            link = 'https://politicsandwar.com/nation/id=' + info_arr[0].strip()
            requester = info_arr[1].strip()
            nation_score = info_arr[2].strip()
            nation_name = info_arr[3].strip()
            embed.add_field(name=nation_name, value='[' + link + ']' + '(' + link + '), ' + 'score: ' + nation_score + ' (Requested by ' + requester + ')', inline=False)
        await ctx.send(embed=embed)

def setup(client):
    client.add_cog(War(client))
