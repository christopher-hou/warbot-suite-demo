import discord
from discord.ext import commands
import traceback
import config

bot_prefix= '!'
client = commands.Bot(command_prefix=bot_prefix, case_insensitive=True)

@client.event
async def on_ready():
    print('Bot Online!')
    print('Name: {}'.format(client.user.name))
    game = discord.Game('WAAARRRRRRRRRR')
    await client.change_presence(activity=game)

@client.event
async def on_message(message):
    if message.author.bot:
        return
    else:
        for membership_role_name in config.membership_role_names:
            role = discord.utils.find(lambda r: r.name == membership_role_name, message.guild.roles)
            if role is not None and role in message.author.roles or message.author.id == config.my_ping_id:
                await client.process_commands(message)
                break

@client.event
async def on_command_error(ctx, exc):
    if not isinstance(exc, commands.CommandNotFound):
        channel = client.get_channel(config.error_channel_id)
        exc = getattr(exc, 'original', exc)
        errormessage = str(traceback.format_exception(exc.__class__, exc, exc.__traceback__))
        while len(errormessage) > 0:
            maxlen = min(len(errormessage), 2000)
            first2000 = errormessage[:maxlen]
            await channel.send(first2000)
            if maxlen != 2000:
                break
            else:
                errormessage = errormessage[2000:]

client.remove_command('help')
@client.command()
async def help(ctx):
    embed = discord.Embed(color = discord.Color.green())
    embed.set_author(name='List of Commands')
    embed.add_field(name='FUN COMMANDS\n------------------\n!ping', value='Check if the bot is online', inline=False)
    embed.add_field(name='!cat', value='That good cat pic stuff', inline=False)
    embed.add_field(name='!dog', value='Don\'t you do it', inline=False)
    embed.add_field(name='!catmeme', value='Posts a random piece of media from the cat channel', inline=False)
    embed.add_field(name='!tifa', value='*peeks*', inline=False)
    embed.add_field(name='!romax', value='🐿️', inline=False)
    embed.add_field(name='!yang', value='Yang ur a CRIMINAL', inline=False)
    embed.add_field(name='!m3', value='Vice what is this lol', inline=False)
    embed.add_field(name='!kyubnyan [id]', value='idk what this does lol go ask kyub', inline=False)
    embed.add_field(name='!moo', value='What day is it in Moscow', inline=False)
    embed.add_field(name='!m8b', value='Magic 8 ball', inline=False)
    embed.add_field(name='!roll [numsides]', value='Roll a dice', inline=False)
    embed.add_field(name='!convert [temp]', value='Convert between Celsius and Fahrenheit', inline=False)
    embed.add_field(name='!remindme [time] (recurringtime) [reminder]', value='Pings you in a specified time with your reminder message. Input a time and optional recurring time in years/months/weeks/days/hours/minutes/seconds (sample time: 1y3M2w1d5h30m15s) or as month/day (3/16)\n!remindme list [all/me] to list reminders (defaults to me)\n!remindme remove [id] to remove your reminder with ID from !remindme me', inline=False)
    embed.add_field(name='MARKET AND RESOURCE COMMANDS\n------------------\n!market', value='Get recent market vals of all resources', inline=False)
    embed.add_field(name='!forceupdatemarket', value='Update market prices to now', inline=False)
    embed.add_field(name='!pricehistory [resource] [days]', value='Get trade history for a resource', inline=False)
    embed.add_field(name='!loot [id/link]', value='Get estimated value and date of most recent loss', inline=False)
    embed.add_field(name='!myloot [copyloot]', value='Estimates value of your resources and how much you\'d lose to raid/pirate', inline=False)
    embed.add_field(name='!spyopval [copyspyop]', value='Get estimated value of pasted spy op', inline=False)
    embed.add_field(name='!lootval [copylootmessage]', value='Get estimated value of pasted loot message', inline=False)
    embed.add_field(name='!banklootval [copybanklootmessage]', value='Get estimated value of pasted bank loot message', inline=False)
    embed.add_field(name='!lootlist [waridlist]', value='Get total estimated value looted from all listed war IDs', inline=False)
    embed.add_field(name='!tradesnipeleaderboard [days]', value='Get biggest trade snipers within specified time period', inline=False)
    await ctx.send(embed=embed)
    embed = discord.Embed(color = discord.Color.green())
    embed.set_author(name='List of Commands (Page 2)')
    embed.add_field(name='INFO AND SPY COMMANDS\n------------------\n!keys', value='Gets number of API requests used so far', inline=False)
    embed.add_field(name='!unitscore', value='Get info for score of all units', inline=False)
    embed.add_field(name='!whois [idlist/linklist]', value='Get nation info', inline=False)
    embed.add_field(name='!nsearch [nationinfo]', value='Returns top 3 results of in-game nation search', inline=False)
    embed.add_field(name='!nationrange [id/link or score]', value='Get nation range', inline=False)
    embed.add_field(name='!spycount [id/link]', value='Get spy estimate of a nation', inline=False)
    embed.add_field(name='!spycountaa [aaid/link]', value='Get spy estimates of all nations in an alliance', inline=False)
    embed.add_field(name='!alliancemil [aaidlist/aalinklist] (lowrange) (highrange)', value='Get full military info of all nations in an alliance (separate IDs with commas)', inline=False)
    embed.add_field(name='!alliancemilonly [aaidlist/aalinklist] (lowrange) (highrange)', value='Same as !alliancemil but without spy information', inline=False)
    embed.add_field(name='!alliancemilpercent [aaidlist/aalinklist] (lowrange) (highrange)', value='Gets the military and military improvement percent of alliances', inline=False)
    embed.add_field(name='!alliancespy [defaaidlist/defaalinklist] [offaaidlist/offaalinklist]', value='Coalition spy planning sheet (separate IDs with commas)', inline=False)
    embed.add_field(name='!offspysheet [aaidlist/aalinklist]', value='Hidude-specific off spy planning sheet', inline=False)
    embed.add_field(name='!defspysheet [aaidlist/aalinklist] (lowrange) (highrange)', value='Hidude-specific def spy planning sheet', inline=False)
    embed.add_field(name='!alliancewars [aaidlist/aalinklist]', value='Get full info for all wars in a list of alliances', inline=False)
    embed.add_field(name='!defwars [aaidlist/aalinklist]', value='Get template for countering defensive wars in a set of alliances', inline=False)
    embed.add_field(name='!infra [nationscore] (mininfra) (aaidlist/aalinklist)', value='Get all cities above a mininum infra within a score range. Defaults to 3000 infra', inline=False)
    embed.add_field(name='!raid [nationscore]', value='Gets some potential good raid targets in your range', inline=False)
    embed.add_field(name='!getpolicy [policy] (aaidlist/aalinklist)', value='Get all nations on a specific policy (w/min score 1000)', inline=False)
    embed.add_field(name='!topcities [days]', value='Ranks the top 100 people with the most cities who are under some days old (must be >1000 score)', inline=False)
    embed.add_field(name='!decom [yourid/yourlink] [targetid/targetlink/targetscore]', value='Prints some suggested ship + tank totals to decom to get into score range', inline=False)
    embed.add_field(name='!com [yourid/yourlink] [targetid/targetlink/targetscore]', value='Prints some suggested unit totals to militarize to get into score range', inline=False)
    embed.add_field(name='!decommmr [startingmmr] [endingmmr] [cities]', value='Prints how much military you need to change to decom MMRs', inline=False)
    embed.add_field(name='!hasproject [aaid/link] [project]', value='Prints what fraction of an alliance have a certain project. Use !hasproject list to list all possible options.', inline=False)
    embed.add_field(name='!projectlist [aaid/link]', value='Lists all projects of each member', inline=False)
    embed.add_field(name='!beigepercentage aaidlist/aalinklist [numdaysstart] [numdaysend] "defaanames"', value='Finds what percentage of wars alliances have beiged since a date', inline=False)
    await ctx.send(embed=embed)
    embed = discord.Embed(color = discord.Color.green())
    embed.set_author(name='List of Commands (Page 3)')
    embed.add_field(name='BATTLE SIM COMMANDS\n------------------\n!resistance [resistance]', value='Get the five fastest ways you can beige an opponent. Extra params include:\n-g -- Excludes ground attacks\n-a -- Excludes airstrikes\n-s -- Excludes naval attacks\n-m -- Excludes missile attacks\n-n -- Excludes nukes', inline=False)
    embed.add_field(name='!longwar [resistance]', value='Get the five slowest ways to just avoid beiging an opponent. Same params as !resistance, except:\n+m -- Includes missile attacks\n+n -- Includes nukes', inline=False)
    embed.add_field(name='!ground (offsoldiers) (offtanks) (defsoldiers) (deftanks) (extra params)', value='Simulates the probabilities for a ground attack. Extra params include:\n(Any #) -- Enemy total population\n-b -- Blitzkrieg war policy\n-f -- Enemy fortified\n-aac -- Attacker has air control\n-dac -- Defender has air control', inline=False)
    embed.add_field(name='!air (offplanes) (defplanes) (extra params)', value='Simulates the probabilities for an airstrike; defaults to dogfights. Extra params include:\n-b -- Blitzkrieg war policy\n-f -- Enemy fortified\n-soldiers -- Target soldiers\n-air -- Target aircraft\n-tanks -- Target tanks\n-ships -- Target ships', inline=False)
    embed.add_field(name='!naval (offships) (defships) (extra params)', value='Simulates the probabilities for a naval attack. Extra params include:\n-b -- Blitzkrieg war policy\n-f -- Enemy fortified', inline=False)
    embed.add_field(name='!spy (offspies) (defspies) (level) (extra params)', value='Simulates the probabilities for a spy attack. Levels: Quick and Dirty = 1, Normal Precautions = 2, Extremely Covert = 3. Extra params include:\n-covert -- Covert war policy\n-arcane -- Enemy arcane war policy\n-tactician -- Enemy tactician war policy\n-sn -- Enemy has Surveillance Network\n-intel -- Gather intel\n-spies -- Assassinate spies\n-terrorize -- Terrorize civilians\n-soldiers -- Sabotage soldiers\n-tanks -- Sabotage tanks\n-planes -- Sabotage planes\n-ships -- Sabotage ships\n-missiles -- Sabotage missiles\n-nukes -- Sabotage nukes', inline=False)
    embed.add_field(name='WAR COMMANDS\n------------------\n!register [id/link]', value='Starts monitoring nations out of beige for you', inline=False)
    embed.add_field(name='!unregister', value='Remove yourself from being monitored', inline=False)
    embed.add_field(name='!minreqs (mintanks) (minplanes) (minships) (mininfra)', value='Sets minimum enemy requirements for you to be pinged at', inline=False)
    embed.add_field(name='!registered', value='Lists all registered nations', inline=False)
    embed.add_field(name='!beigemonitor [add/remove] [id/link]', value='Pings you when targets leave beige', inline=False)
    embed.add_field(name='!beigemonitored', value='Lists all nations being monitored for leaving beige', inline=False)
    embed.add_field(name='WAR CHANNEL COMMANDS\n------------------\n!war [targetid/targetlink] [ping1] [ping2] ... [ping8]', value='Create a war channel for a target', inline=False)
    embed.add_field(name='!addwar [targetid/targetlink]', value='View all active wars a nation is fighting', inline=False)
    embed.add_field(name='!updateall', value='Force updates all war channels to current unit/MAP counts', inline=False)
    embed.add_field(name='!add [ping1] (nationid/nationlink)', value='Add someone to a war channel. Optional nationid only if person added is outside the alliance', inline=False)
    embed.add_field(name='!leave', value='Remove yourself from a war channel', inline=False)
    embed.add_field(name='!close', value='Delete a war channel (gov only)', inline=False)
    await ctx.send(embed=embed)

client.load_extension('cogs.admin')
client.load_extension('cogs.fun')
client.load_extension('cogs.info')
client.load_extension('cogs.marketmonitor')
client.load_extension('cogs.sim')
client.load_extension('cogs.war')
client.load_extension('cogs.warchannel')

client.run(config.TOKEN)
