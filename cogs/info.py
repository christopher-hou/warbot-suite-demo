import discord
from discord.ext import commands
import aiohttp, bs4, gspread, asyncio, csv, math
from datetime import datetime, timedelta, timezone
from google.oauth2.service_account import Credentials
from gspread_formatting import *
from pnw_api import execute_query
from helper import *
import config

class Info(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

    @commands.command()
    async def keys(self, ctx):
        mejson, return_val, _ = await execute_query('me', '', config.API_KEY)
        if return_val == 0:
            await ctx.send('This key has used ' + str(mejson['requests']) + '/' + str(mejson['max_requests']) + ' requests total.')
        else:
            await ctx.send('Page loading failed, please try again...')

    @commands.command()
    async def unitscore(self, ctx):
        await ctx.send('`Military Score = (Soldiers * 0.0004) + (Tanks * 0.025) + (Aircraft * 0.3) + (Ships * 1) + (Missiles * 5) + (Nuclear Weapons * 15)`'),

    @commands.command()
    async def whois(self, ctx, nationid=None):
        nationlist = [await removelink(nationid) for nationid in nationid.split(',')]
        for nationid in nationlist:
            if nationid is None:
                await ctx.send('Not enough arguments. Make sure you\'re doing !whois [id].')
            elif not nationid.isnumeric():
                await ctx.send('Not a valid nation id.')
            else:
                args = 'id: {}'.format(nationid)
                userjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
                if return_val >= 2:
                    await ctx.send('Page loading failed, please try again...')
                elif return_val == 1 or len(userjson) == 0:
                    await ctx.send('Not a valid nation id.')
                elif return_val == 0:
                    userjson = userjson[0]
                    nationname = userjson['nation_name']
                    name = userjson['leader_name']
                    alliance = userjson['alliance']['name'] if userjson['alliance'] is not None else 'None'
                    score = str(userjson['score'])
                    cities = str(userjson['num_cities'])
                    infra = 0
                    for city in userjson['cities']:
                        infra += city['infrastructure']
                    infrapercity = str(round(float(infra) / int(cities)))
                    beige = str(userjson['beige_turns'])
                    soldiers = str(userjson['soldiers'])
                    tanks = str(userjson['tanks'])
                    planes = str(userjson['aircraft'])
                    ships = str(userjson['ships'])
                    embed = discord.Embed(
                        title = nationname,
                        description = '[' + name + ']' + '(https://politicsandwar.com/nation/id=' + nationid + ') | ' + alliance,
                        color = discord.Color.green())
                    val1 = score + ' ns | ' + cities + ' cities | ' + infrapercity + ' infra avg | ' + beige + ' beige turns'
                    val2 = soldiers + ' <:pnwsoldier:778890355483082762> | '  + tanks + ' <:pnwtank:778890355785072650> | ' + planes + ' <:pnwplane:778890355457654814> | ' + ships + ' <:pnwship:778890355545735198>'
                    embed.add_field(name='Information', value=val1+'\n\n'+val2, inline=False)
                    await ctx.send(embed=embed)

    @commands.command()
    async def nsearch(self, ctx, *args):
        if len(args) == 0:
            await ctx.send('Not enough arguments. Make sure you\'re doing !nsearch nationinfo.')
        arg = args[0]
        for word in args[1:]:
            arg = arg + ' ' + word
        arg = arg.replace(' ', '+')
        url = 'https://politicsandwar.com/index.php?id=15&keyword=' + arg + '&cat=everything&ob=score&od=DESC&maximum=15&minimum=0&search=Go'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as r:
                if r.status == 200:
                    text = await r.read()
                    soup = bs4.BeautifulSoup(text.decode('utf-8'), 'html.parser')
                    table = soup.find_all(class_='nationtable')
                    rows = table[0].find_all('tr')
                    numsearched = 0
                    for row in rows:
                        if numsearched == 3:
                            break
                        data = row.find_all('td')
                        if len(data) > 1:
                            links = data[1].find_all('a')
                            if len(links) >= 1:
                                link = links[0]['href']
                                await ctx.send(link)
                                numsearched += 1
                    if numsearched == 0:
                        await ctx.send('No nations found!')

    @commands.command(aliases=['range', 'warrange', 'scorerange'])
    async def nationrange(self, ctx, arg=None):
        arg = await removelink(arg)
        if arg is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !nationrange [id].')
        elif not arg.replace('.', '').isnumeric():
            await ctx.send('Not a valid nation id.')
        else:
            args = 'id: {}'.format(arg)
            userjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
            if return_val >= 2:
                await ctx.send('Page loading failed, please try again...')
            elif return_val == 1 or len(userjson) == 0:
                await ctx.send('Not a valid nation id.')
            elif return_val == 0:
                userjson = userjson[0]
                nationname = userjson['nation_name']
                score = round(float(userjson['score']))
                loweroff = str(round(score * 3 / 4))
                upperoff = str(round(score * 5 / 2))
                lowerdef = str(round(score * 2 / 5))
                upperdef = str(round(score * 4 / 3))
                lowerspy = str(round(score * 2 / 5))
                upperspy = str(round(score * 5 / 2))
                embed = discord.Embed(
                    title = nationname,
                    description = 'Score: ' + str(score) + '\nOffensive Range: ' + loweroff + ' - ' + upperoff + '\nDefensive Range: ' + lowerdef + ' - ' + upperdef + '\nSpy Range: ' + lowerspy + ' - ' + upperspy,
                    color = discord.Color.green())
                await ctx.send(embed=embed)
            else:
                score = float(arg)
                loweroff = str(round(score * 3 / 4))
                upperoff = str(round(score * 5 / 2))
                lowerdef = str(round(score * 2 / 5))
                upperdef = str(round(score * 4 / 3))
                lowerspy = str(round(score * 2 / 5))
                upperspy = str(round(score * 5 / 2))
                embed = discord.Embed(
                    title = str(score),
                    description = 'Score: ' + str(score) + '\nOffensive Range: ' + loweroff + ' - ' + upperoff + '\nDefensive Range: ' + lowerdef + ' - ' + upperdef + '\nSpy Range: ' + lowerspy + ' - ' + upperspy,
                    color = discord.Color.green())
                await ctx.send(embed=embed)

    @commands.command(aliases=['spies'])
    async def spycount(self, ctx, nationid=None):
        nationid = await removelink(nationid)
        if nationid is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !spycount [id].')
        elif not nationid.isnumeric():
            await ctx.send('Not a valid nation id.')
        else:
            args = 'id: {}'.format(nationid)
            nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
            if return_val >= 2:
                await ctx.send('Page loading failed, please try again...')
            elif return_val == 1 or len(nationsjson) == 0:
                await ctx.send('Nation ID ' + str(nationid) + ' does not exist!')
            elif return_val == 0:
                nationjson = nationsjson[0]
                nationname = nationjson['nation_name']
                numspies = nationjson['spies']
                await ctx.send(nationname + ': ' + str(numspies) + ' spies')

    async def nationslist(self, allianceid):
        args = 'first: 500, alliance_id: {}, alliance_position: [2, 5], orderBy: {{column: SCORE, order: DESC}}'.format(allianceid)
        nationsjson, _, _ = await execute_query('nations', args, config.V3_API_KEY)
        embeds = []
        num_fields = 0
        embed = discord.Embed(color = discord.Color.green())
        for i, nation in enumerate(nationsjson):
            nationid = str(nation['id'])
            leader = nation['leader_name']
            score = round(float(nation['score']))
            cities = str(nation['num_cities'])
            lowerbd = round(score * 3 / 4)
            upperbd = round(score * 5 / 2)
            soldiers = str(nation['soldiers'])
            tanks = str(nation['tanks'])
            planes = str(nation['aircraft'])
            ships = str(nation['ships'])
            spies = str(nation['spies'])
            if nation['spy_attacks'] is None:
                can_spy = ':question:'
            elif nation['spy_attacks'] != 2:
                can_spy = '✅'
            else:
                can_spy = '❌'
            totalslots = "5"
            if nation['pirate_economy']:
                totalslots = "6"
            if nation['advanced_pirate_economy']:
                totalslots = "7"
            numoffwars = str(nation['offensive_wars_count'])
            numdefwars = str(nation['defensive_wars_count'])
            header = leader + ' | C' + cities + ' | https://politicsandwar.com/nation/id=' + nationid
            nationinfo = str(score) + '** | **' + str(lowerbd) + '↓**/**' + str(upperbd) + '↑ **|** ' + soldiers + '💂' + tanks + '⚙' + planes + '✈' + ships + '⛵' + spies + '🕵️' + can_spy + ' **|** ' + numoffwars + '/' + totalslots + ' off ' + numdefwars + '/3 def'
            if num_fields == 20:
                embeds.append(embed)
                embed = discord.Embed(color = discord.Color.green())
                num_fields = 0
            embed.add_field(name=header, value=nationinfo, inline=False)
            num_fields += 1
            if i == len(nationsjson) - 1:
                embeds.append(embed)
        return embeds

    @commands.command()
    async def oblivion(self, ctx):
        for alliance in config.ALLIANCES:
            embeds = await self.nationslist(alliance)
            for embed in embeds:
                await ctx.send(embed=embed)

    @commands.command()
    async def guardian(self, ctx):
        embeds = await self.nationslist(619)
        for embed in embeds:
            await ctx.send(embed=embed)

    async def spycountaahelper(self, nation, nations):
        nationid = nation['id']
        nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "Link")'
        nationname = nation['nation_name']
        lastactive = round((datetime.now(timezone.utc).replace(tzinfo=None) - datetime.strptime(nation['last_active'], '%Y-%m-%dT%H:%M:%S+00:00')).total_seconds() / 60 / 60 / 24, 2)
        defwarpolicy = nation['war_policy'].title()
        score = nation['score']
        lowerbd = int(float(score) * 2 / 5)
        upperbd = int(float(score) * 4 / 3)
        lowerspybd = int(float(score) * 4 / 10)
        upperspybd = int(float(score) * 10 / 4)
        numspies = nation['spies']
        nations.writerow([nationlink, nationid, nationname, score, lowerbd, upperbd, defwarpolicy, lastactive, lowerspybd, upperspybd, numspies])

    @commands.command()
    async def spycountaa(self, ctx, allianceid=None):
        allianceid = await removeaalink(allianceid)
        if allianceid is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !spycountaa [aaid].')
        elif not allianceid.isnumeric():
            await ctx.send('Not a valid alliance id.')
        else:
            totalrows = 1
            args = 'first: 500, vmode: false, page: 1, alliance_id: {}'.format(allianceid)
        nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
        if return_val >= 2:
            await ctx.send('Page loading failed, please try again...')
        elif return_val == 1 or len(nationsjson) == 0:
            await ctx.send('No matching nations!')
        elif return_val == 0:
            await createblankfile('alliancespies.csv')
            with open('alliancespies.csv', mode='w', newline='') as csvfile:
                nations = csv.writer(csvfile, delimiter=',')
                nations.writerow(['Link', 'Nation ID', 'Name', 'Score', 'Lower Bd', 'Upper Bd', 'Policy', 'Last Active', 'Lower Spy Bd', 'Upper Spy Bd', 'Spies'])
                aaname = nationsjson[0]['alliance']['name']
                await ctx.send('Getting all spy counts in ' + aaname + ', this might take a little...')
                tasks = []
                for nation in nationsjson:
                    if nation['alliance_position'] != 'APPLICANT':
                        totalrows += 1
                        tasks.append(self.spycountaahelper(nation, nations))
                await asyncio.gather(*tasks)
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            credentials = Credentials.from_service_account_file(
                'politics-and-war-302523-9e563382c400.json',
                scopes=scopes
            )
            gc = gspread.authorize(credentials)
            sh = gc.create(aaname + ' Spy Sheet ' + str(datetime.now().date()))
            sh.share(config.EMAIL, perm_type='anyone', role='writer')
            content = open('alliancespies.csv', 'r').read()
            gc.import_csv(sh.id, content)
            worksheet = sh.get_worksheet(0)
            worksheet.freeze(rows=1)
            worksheet.resize(rows=totalrows, cols=11)
            worksheet.sort((4, 'des'))
            worksheet.format('1:1', {'textFormat': {'bold': True}})
            rule1 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('G2:G', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Covert']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule2 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('G2:G', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Arcane']),
                    format=CellFormat(backgroundColor=Color(1,0,0))
                )
            )
            rule3 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('G2:G', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Fortress']),
                    format=CellFormat(backgroundColor=Color(0,0,1))
                )
            )
            rule4 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('K2:K', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['40']),
                    format=CellFormat(backgroundColor=Color(0,1,0))
                )
            )
            rule5 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('K2:K', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['30']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule6 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('K2:K', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['20']),
                    format=CellFormat(backgroundColor=Color(0.392,0.584,0.929))
                )
            )
            rules = get_conditional_format_rules(worksheet)
            rules.append(rule1)
            rules.append(rule2)
            rules.append(rule3)
            rules.append(rule4)
            rules.append(rule5)
            rules.append(rule6)
            rules.save()
            link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
            await ctx.send('Finished! Link: ' + link)
        else:
            await ctx.send('Page loading failed, please try again...')

    async def alliancemilhelper(self, nationid, nations, nation):
        nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "Link")'
        score = nation['score']
        nationname = nation['nation_name']
        alliance = nation['alliance']['name']
        defwarpolicy = nation['war_policy'].title()
        lastactive = round((datetime.now(timezone.utc).replace(tzinfo=None) - datetime.strptime(nation['last_active'], '%Y-%m-%dT%H:%M:%S+00:00')).total_seconds() / 60 / 60 / 24, 2)
        lowerbd = int(float(score) * 2 / 5)
        upperbd = int(float(score) * 4 / 3)
        lowerspybd = int(float(score) * 4 / 10)
        upperspybd = int(float(score) * 10 / 4)
        defwars = 0
        offwars = 0
        for war in nation['wars']:
            if str(war['att_id']) == str(nationid):
                offwars += 1
            else:
                defwars += 1
        cities = nation['num_cities']
        soldiers = nation['soldiers']
        tanks = nation['tanks']
        planes = nation['aircraft']
        ships = nation['ships']
        missiles = nation['missiles']
        nukes = nation['nukes']
        spysat = nation['spy_satellite']
        spyslotted = nation['espionage_available']
        beiged = nation['color'] == 'beige'
        if spysat == False:
            spysat = 'No'
        elif spysat == True:
            spysat = 'Yes'
        if spyslotted == True:
            spyslotted = 'No'
        elif spyslotted == False:
            spyslotted = 'Yes'
        if beiged:
            beiged = 'Yes'
        else:
            beiged = 'No'
        numspies = nation['spies']
        nations.writerow([nationlink, nationid, nationname, alliance, cities, score, lowerbd, upperbd, defwarpolicy, lastactive, defwars, beiged, offwars, soldiers, tanks, planes, ships, missiles, nukes, lowerspybd, upperspybd, numspies, spysat, spyslotted])

    @commands.command()
    async def alliancemil(self, ctx, aaidlist=None, lowrange=0, highrange=999999):
        if aaidlist is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !alliancemil aaidlist.')
        else:
            aalist = [int(await removeaalink(aaid.strip())) for aaid in aaidlist.split(',')]
            await ctx.send('Getting alliances ' + str(aalist))
            headerwritten = False
            allaas = set()
            totalrows = 1
            await createblankfile('alliancemil.csv')
            with open('alliancemil.csv', mode='w', newline='') as csvfile:
                pagenum = 1
                hasMorePages = True
                while hasMorePages:
                    args = 'first: 500, vmode: false, page: {}, min_score: {}, max_score: {}, alliance_id: {}'.format(pagenum, lowrange, highrange, aalist)
                    nationsjson, return_val, hasMorePages = await execute_query('nations', args, config.V3_API_KEY)
                    if return_val >= 2:
                        await ctx.send('Loading failed. Usually this means the API is having issues, please try running the command again.')
                        return
                    elif return_val == 1 or len(nationsjson) == 0:
                        await ctx.send('Not a valid alliance or list of alliances.')
                        return
                    elif return_val == 0:
                        nations = csv.writer(csvfile, delimiter=',')
                        if not headerwritten:
                            nations.writerow(['Link', 'Nation ID', 'Name', 'Alliance', 'Cities', 'Score', 'Lower Bd', 'Upper Bd', 'Policy', 'Last Active', 'Def Wars', 'Beiged?', 'Off Wars', 'Soldiers', 'Tanks', 'Planes', 'Ships', 'Missiles', 'Nukes', 'Lower Spy Bd', 'Upper Spy Bd', 'Spies', 'Spy Sat?', 'Spy Slotted?'])
                            headerwritten = True
                        tasks = []
                        for nation in nationsjson:
                            if nation['alliance_position'] != 'APPLICANT':
                                if nation['alliance'] is not None:
                                    allaas.add(nation['alliance']['name'])
                                totalrows += 1
                                tasks.append(self.alliancemilhelper(nation['id'], nations, nation))
                        await asyncio.gather(*tasks)
                        if hasMorePages:
                            pagenum += 1
                if allaas:
                    await ctx.send('Getting all military and spy counts in ' + ','.join(allaas) + ', this might take a little...')
            if allaas == set():
                return
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            credentials = Credentials.from_service_account_file(
                'politics-and-war-302523-9e563382c400.json',
                scopes=scopes
            )
            gc = gspread.authorize(credentials)
            sh = gc.create(','.join(allaas) + ' Milcom Sheet (Scraped ' + str(datetime.now()) + ')')
            sh.share(config.EMAIL, perm_type='anyone', role='writer')
            content = open('alliancemil.csv', 'r').read()
            gc.import_csv(sh.id, content)
            worksheet = sh.get_worksheet(0)
            worksheet.resize(rows=totalrows, cols=24)
            worksheet.freeze(rows=1)
            worksheet.sort((6, 'des'))
            worksheet.format('1:1', {'textFormat': {'bold': True}})
            rule1 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('I2:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Covert']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule2 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('I2:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Arcane']),
                    format=CellFormat(backgroundColor=Color(1,0,0))
                )
            )
            rule3 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('I2:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Fortress']),
                    format=CellFormat(backgroundColor=Color(0,0,1))
                )
            )
            rule4 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('K2:K', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['3']),
                    format=CellFormat(backgroundColor=Color(1,0.078,0.576))
                )
            )
            rule5 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('L2:L', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Yes']),
                    format=CellFormat(backgroundColor=Color(0.835,0.757,0.420))
                )
            )
            rule6 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('M2:M', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['6']),
                    format=CellFormat(backgroundColor=Color(0,0.25,0))
                )
            )
            rule7 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('M2:M', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['5']),
                    format=CellFormat(backgroundColor=Color(0,0.4,0))
                )
            )
            rule8 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('M2:M', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['4']),
                    format=CellFormat(backgroundColor=Color(0,0.55,0))
                )
            )
            rule9 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('M2:M', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['3']),
                    format=CellFormat(backgroundColor=Color(0,0.7,0))
                )
            )
            rule10 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('M2:M', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['2']),
                    format=CellFormat(backgroundColor=Color(0,0.85,0))
                )
            )
            rule11 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('M2:M', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['1']),
                    format=CellFormat(backgroundColor=Color(0,1,0))
                )
            )
            rule12 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('R2:R', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['1']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule13 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('S2:S', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['1']),
                    format=CellFormat(backgroundColor=Color(1,0,0))
                )
            )
            rule14 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('V2:V', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['40']),
                    format=CellFormat(backgroundColor=Color(0,1,0))
                )
            )
            rule15 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('V2:V', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['30']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule16 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('V2:V', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['20']),
                    format=CellFormat(backgroundColor=Color(0.392,0.584,0.929))
                )
            )
            rule17 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('A:X', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('CUSTOM_FORMULA', ['=$X1="Yes"']),
                    format=CellFormat(backgroundColor=Color(0.3,0.3,0.3))
                )
            )
            rule18 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('A:X', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('CUSTOM_FORMULA', ['=$L1="Yes"']),
                    format=CellFormat(backgroundColor=Color(0.835,0.757,0.420))
                )
            )
            rules = get_conditional_format_rules(worksheet)
            rules.append(rule1)
            rules.append(rule2)
            rules.append(rule3)
            rules.append(rule4)
            rules.append(rule5)
            rules.append(rule6)
            rules.append(rule7)
            rules.append(rule8)
            rules.append(rule9)
            rules.append(rule10)
            rules.append(rule11)
            rules.append(rule12)
            rules.append(rule13)
            rules.append(rule14)
            rules.append(rule15)
            rules.append(rule16)
            rules.append(rule17)
            rules.append(rule18)
            rules.save()
            link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
            await ctx.send('Finished! Link: ' + link)

    async def alliancemilonlyhelper(self, nationid, nations, nation):
        nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "Link")'
        score = nation['score']
        alliance = nation['alliance']['name']
        nationname = nation['nation_name']
        soldiers = nation['soldiers']
        tanks = nation['tanks']
        planes = nation['aircraft']
        ships = nation['ships']
        defwars = 0
        offwars = 0
        for war in nation['wars']:
            if str(war['att_id']) == str(nationid):
                offwars += 1
            else:
                defwars += 1
        cities = nation['num_cities']
        lastactive = round((datetime.now(timezone.utc).replace(tzinfo=None) - datetime.strptime(nation['last_active'], '%Y-%m-%dT%H:%M:%S+00:00')).total_seconds() / 60 / 60 / 24, 2)
        percenttanks = round(int(tanks) / int(cities) / 1250 * 100)
        percentplanes = round(int(planes) / int(cities) / 75 * 100)
        beiged = nation['color'] == 'beige'
        if beiged:
            beiged = 'Yes'
        else:
            beiged = 'No'
        beigeturns = nation['beige_turns']
        vmodeturns = nation['vacation_mode_turns']
        totalinfra = 0
        for city in nation['cities']:
            totalinfra += city['infrastructure']
        avginfra = round(totalinfra / int(cities))
        nations.writerow([nationlink, alliance, nationname, score, soldiers, tanks, planes, ships, offwars, defwars, cities, lastactive, percenttanks, percentplanes, beiged, beigeturns, vmodeturns, avginfra])

    @commands.command()
    async def alliancemilonly(self, ctx, aaidlist=None, lowrange=0, highrange=999999):
        if aaidlist is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !alliancemil aaidlist.')
        else:
            aalist = [int(await removeaalink(aaid.strip())) for aaid in aaidlist.split(',')]
            await ctx.send('Getting alliances ' + str(aalist))
            headerwritten = False
            allaas = set()
            totalrows = 1
            await createblankfile('alliancemil.csv')
            with open('alliancemil.csv', mode='w', newline='') as csvfile:
                pagenum = 1
                hasMorePages = True
                while hasMorePages:
                    args = 'first: 500, page: {}, min_score: {}, max_score: {}, alliance_id: {}'.format(pagenum, lowrange, highrange, aalist)
                    nationsjson, return_val, hasMorePages = await execute_query('nations', args, config.V3_API_KEY)
                    if return_val >= 2:
                        await ctx.send('Loading failed. Usually this means the API is having issues, please try running the command again.')
                        return
                    elif return_val == 1 or len(nationsjson) == 0:
                        await ctx.send('Not a valid alliance or list of alliances.')
                        return
                    elif return_val == 0:
                        nations = csv.writer(csvfile, delimiter=',')
                        if not headerwritten:
                            nations.writerow(['Link', 'Alliance', 'Name', 'Score', 'Soldiers', 'Tanks', 'Planes', 'Ships', 'Off Wars', 'Def Wars', 'Cities', 'Last Active', '% Tanks', '% Planes', 'Beiged?', 'Beige Turns', 'Vmode Turns', 'Infra Per City'])
                            headerwritten = True
                        tasks = []
                        for nation in nationsjson:
                            if nation['alliance_position'] != 'APPLICANT':
                                if nation['alliance'] is not None:
                                    allaas.add(nation['alliance']['name'])
                                totalrows += 1
                                tasks.append(self.alliancemilonlyhelper(nation['id'], nations, nation))
                        await asyncio.gather(*tasks)
                        if hasMorePages:
                            pagenum += 1
                if allaas:
                    await ctx.send('Getting all military counts in ' + ','.join(allaas) + ', this might take a little...')
            if allaas == set():
                return
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            credentials = Credentials.from_service_account_file(
                'politics-and-war-302523-9e563382c400.json',
                scopes=scopes
            )
            gc = gspread.authorize(credentials)
            sh = gc.create(','.join(allaas) + ' Milcom Sheet (Scraped ' + str(datetime.now()) + ')')
            sh.share(config.EMAIL, perm_type='anyone', role='writer')
            content = open('alliancemil.csv', 'r').read()
            gc.import_csv(sh.id, content)
            worksheet = sh.get_worksheet(0)
            worksheet.resize(rows=totalrows, cols=18)
            worksheet.freeze(rows=1)
            worksheet.sort((10, 'des'))
            worksheet.format('1:1', {'textFormat': {'bold': True}})
            rule1 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('I2:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['6']),
                    format=CellFormat(backgroundColor=Color(0,0.25,0))
                )
            )
            rule2 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('I2:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['5']),
                    format=CellFormat(backgroundColor=Color(0,0.4,0))
                )
            )
            rule3 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('I2:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['4']),
                    format=CellFormat(backgroundColor=Color(0,0.55,0))
                )
            )
            rule4 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('I2:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['3']),
                    format=CellFormat(backgroundColor=Color(0,0.7,0))
                )
            )
            rule5 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('I2:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['2']),
                    format=CellFormat(backgroundColor=Color(0,0.85,0))
                )
            )
            rule6 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('I2:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['1']),
                    format=CellFormat(backgroundColor=Color(0,1,0))
                )
            )
            rule7 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('J2:J', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['3']),
                    format=CellFormat(backgroundColor=Color(1,0.078,0.576))
                )
            )
            rule8 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('O2:O', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Yes']),
                    format=CellFormat(backgroundColor=Color(0.835,0.757,0.420))
                )
            )
            rules = get_conditional_format_rules(worksheet)
            rules.append(rule1)
            rules.append(rule2)
            rules.append(rule3)
            rules.append(rule4)
            rules.append(rule5)
            rules.append(rule6)
            rules.append(rule7)
            rules.append(rule8)
            rules.save()
            link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
            await ctx.send('Finished! Link: ' + link)

    async def alliancemilpercenthelper(self, nationid, nations, nation):
        nationname = nation['nation_name']
        nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "' + nationname + '")'
        name = nation['leader_name']
        alliance = nation['alliance']['name']
        cities = nation['num_cities']
        defwarpolicy = nation['war_policy'].title()
        percentsoldiers = round(float(nation['soldiers']) / (cities * 15000), 2)
        percenttanks = round(float(nation['tanks']) / (cities * 1250), 2)
        percentplanes = round(float(nation['aircraft']) / (cities * 75), 2)
        percentships = round(float(nation['ships']) / (cities * 15), 2)
        percentmilitarized = round((percentsoldiers + percenttanks + percentplanes + percentships) / 4, 2)
        totalbarracks = totalfactories = totalhangars = totaldrydocks = 0
        for city in nation['cities']:
            totalbarracks += city['barracks']
            totalfactories += city['factory']
            totalhangars += city['hangar']
            totaldrydocks += city['drydock']
            avgbarracks = round(float(totalbarracks) / cities, 2)
            avgfactories = round(float(totalfactories) / cities, 2)
            avghangars = round(float(totalhangars) / cities, 2)
            avgdrydocks = round(float(totaldrydocks) / cities, 2)
            percentimprovs = round((avgbarracks / 5 + avgfactories / 5 + avghangars / 5 + avgdrydocks / 3) / 4, 2)
        nations.writerow([nationlink, name, alliance, cities, defwarpolicy, percentsoldiers, percenttanks, percentplanes, percentships, avgbarracks, avgfactories, avghangars, avgdrydocks, percentmilitarized, percentimprovs])

    @commands.command()
    async def alliancemilpercent(self, ctx, aaidlist=None, lowrange=0, highrange=999999):
        if aaidlist is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !alliancemilpercent aaidlist.')
        else:
            aalist = [int(await removeaalink(aaid.strip())) for aaid in aaidlist.split(',')]
            await ctx.send('Getting alliances ' + str(aalist))
            headerwritten = False
            allaas = set()
            totalrows = 1
            await createblankfile('alliancemilpercent.csv')
            with open('alliancemilpercent.csv', mode='w', newline='') as csvfile:
                pagenum = 1
                hasMorePages = True
                while hasMorePages:
                    args = 'first: 500, page: {}, min_score: {}, max_score: {}, alliance_id: {}'.format(pagenum, lowrange, highrange, aalist)
                    nationsjson, return_val, hasMorePages = await execute_query('nations', args, config.V3_API_KEY)
                    if return_val >= 2:
                        await ctx.send('Page loading failed, please try again...')
                        return
                    elif return_val == 1 or len(nationsjson) == 0:
                        await ctx.send('Not a valid alliance or list of alliances.')
                        return
                    elif return_val == 0:
                        nations = csv.writer(csvfile, delimiter=',')
                        if not headerwritten:
                            nations.writerow(['Link', 'Name', 'Alliance', 'Cities', 'Policy', '% Soldiers', '% Tanks', '% Planes', '% Ships', 'Barracks/City', 'Factories/City', 'Hangars/City', 'Drydocks/City', '% Mil', '% Improvs'])
                            headerwritten = True
                        tasks = []
                        for nation in nationsjson:
                            if nation['alliance_position'] != 'APPLICANT':
                                if nation['alliance'] is not None:
                                    allaas.add(nation['alliance']['name'])
                                totalrows += 1
                                tasks.append(self.alliancemilpercenthelper(nation['id'], nations, nation))
                        await asyncio.gather(*tasks)
                        if hasMorePages:
                            pagenum += 1
                if allaas:
                    await ctx.send('Getting all military percentage counts in ' + ','.join(allaas) + ', this might take a little...')
            if allaas == set():
                return
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            credentials = Credentials.from_service_account_file(
                'politics-and-war-302523-9e563382c400.json',
                scopes=scopes
            )
            gc = gspread.authorize(credentials)
            sh = gc.create(','.join(allaas) + ' Militarization Percentage Sheet (Scraped ' + str(datetime.now()) + ')')
            sh.share(config.EMAIL, perm_type='anyone', role='writer')
            content = open('alliancemilpercent.csv', 'r').read()
            gc.import_csv(sh.id, content)
            worksheet = sh.get_worksheet(0)
            worksheet.resize(rows=totalrows, cols=15)
            worksheet.freeze(rows=1)
            worksheet.sort((2, 'asc'))
            worksheet.sort((4, 'des'))
            worksheet.format('1:1', {'textFormat': {'bold': True}})
            body = {
                'requests': [
                    {
                        'repeatCell': {
                            'range': {
                                'sheetId': worksheet.id,
                                'startColumnIndex': 5,
                                'endColumnIndex': 9,
                            },
                            'cell': {
                                'userEnteredFormat': {
                                    'numberFormat': {
                                        'type': 'PERCENT',
                                        'pattern': '##0%'
                                    }
                                }
                            },
                            'fields': 'userEnteredFormat.numberFormat'
                        }
                    }
                ]
            }
            sh.batch_update(body)
            body = {
                'requests': [
                    {
                        'repeatCell': {
                            'range': {
                                'sheetId': worksheet.id,
                                'startColumnIndex': 13,
                                'endColumnIndex': 15,
                            },
                            'cell': {
                                'userEnteredFormat': {
                                    'numberFormat': {
                                        'type': 'PERCENT',
                                        'pattern': '##0%'
                                    }
                                }
                            },
                            'fields': 'userEnteredFormat.numberFormat'
                        }
                    }
                ]
            }
            sh.batch_update(body)
            rule1 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('E2:E', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Covert']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule2 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('E2:E', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Arcane']),
                    format=CellFormat(backgroundColor=Color(1,0,0))
                )
            )
            rule3 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('E2:E', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Fortress']),
                    format=CellFormat(backgroundColor=Color(0,0,1))
                )
            )
            rule4 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('F2:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['0.9']),
                    format=CellFormat(backgroundColor=Color(0.957,0.780,0.765))
                )
            )
            rule5 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('F2:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['0.8']),
                    format=CellFormat(backgroundColor=Color(0.988,0.910,0.698))
                )
            )
            rule6 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('J2:L', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['4.5']),
                    format=CellFormat(backgroundColor=Color(0.957,0.780,0.765))
                )
            )
            rule7 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('J2:L', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['3.5']),
                    format=CellFormat(backgroundColor=Color(0.988,0.910,0.698))
                )
            )
            rule8 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('M2:M', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['2.5']),
                    format=CellFormat(backgroundColor=Color(0.957,0.780,0.765))
                )
            )
            rule9 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('M2:M', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['1.5']),
                    format=CellFormat(backgroundColor=Color(0.988,0.910,0.698))
                )
            )
            rules = get_conditional_format_rules(worksheet)
            rules.append(rule1)
            rules.append(rule2)
            rules.append(rule3)
            rules.append(rule4)
            rules.append(rule5)
            rules.append(rule6)
            rules.append(rule7)
            rules.append(rule8)
            rules.append(rule9)
            rules.save()
            link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
            await ctx.send('Finished! Link: ' + link)

    async def alliancespydefhelper(self, userjson, nations):
        leadername = userjson['leader_name']
        nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(userjson['id']) + '", "' + leadername + '")'
        nationname = userjson['nation_name']
        alliance = userjson['alliance']['name']
        defwarpolicy = userjson['war_policy'].title()
        score = userjson['score']
        lowerspybd = int(float(score) * 4 / 10)
        upperspybd = int(float(score) * 10 / 4)
        spysat = userjson['spy_satellite']
        spyslotted = userjson['espionage_available']
        if spysat == False:
            spysat = 'No'
        elif spysat == True:
            spysat = 'Yes'
        if spyslotted == True:
            spyslotted = 'No'
        elif spyslotted == False:
            spyslotted = 'Yes'
        numspies = userjson['spies']
        nations.writerow([nationlink, nationname, alliance, defwarpolicy, lowerspybd, upperspybd, numspies, spysat, spyslotted])

    async def alliancespyoffhelper(self, userjson, nations):
        leadername = userjson['leader_name']
        nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(userjson['id']) + '", "' + leadername + '")'
        nationname = userjson['nation_name']
        score = userjson['score']
        nations.writerow([nationlink, nationname, score])

    @commands.command()
    async def alliancespy(self, ctx, defaas=None, offaas=None):
        if defaas is None or offaas is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !alliancespy defaaidlist offaaidlist.')
        else:
            defaaslist = [await removeaalink(aaid.strip()) for aaid in defaas.split(',')]
            offaaslist = [await removeaalink(aaid.strip()) for aaid in offaas.split(',')]
            defheaderwritten = False
            offheaderwritten = False
            alldefaas = ''
            offaa = ''
            totaldefrows = 0
            totaloffrows = 0
            await createblankfile('defspy.csv')
            with open('defspy.csv', mode='w', newline='') as csvfile:
                await ctx.send('---GETTING ALL DEFENSIVE config.ALLIANCES---')
                for defaa in defaaslist:
                    args = 'id: {}'.format(defaa)
                    alliancejson, return_val, _ = await execute_query('alliances', args, config.V3_API_KEY)
                    if return_val >= 2:
                        await ctx.send('Page loading failed, please try again...')
                    elif return_val == 1 or len(alliancejson) == 0:
                        await ctx.send('Alliance ID ' + str(defaa) + ' is not a valid alliance.')
                    elif return_val == 0:
                        alliancejson = alliancejson[0]
                        nations = csv.writer(csvfile, delimiter=',')
                        if not defheaderwritten:
                            nations.writerow(['Leader Name', 'Nation Name', 'Alliance', 'Policy', 'Lower Spy Bd', 'Upper Spy Bd', 'Spies', 'Spy Sat?', 'Spy Slotted?'])
                            defheaderwritten = True
                        totaldefrows += len(alliancejson['nations'])
                        aaname = alliancejson['name']
                        if len(alldefaas) == 0:
                            alldefaas = aaname
                        else:
                            alldefaas += ',' + aaname
                        await ctx.send('Getting all spy counts in ' + aaname + ', this might take a little...')
                        tasks = []
                        for nation in alliancejson['nations']:
                            tasks.append(self.alliancespydefhelper(nation, nations))
                        await asyncio.gather(*tasks)
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            credentials = Credentials.from_service_account_file(
                'politics-and-war-302523-9e563382c400.json',
                scopes=scopes
            )
            gc = gspread.authorize(credentials)
            sh = gc.create(alldefaas + ' Def Spy Sheet (Scraped ' + str(datetime.now()) + ')')
            sh.share(config.EMAIL, perm_type='anyone', role='writer')
            content = open('defspy.csv', 'r').read()
            gc.import_csv(sh.id, content)
            worksheet = sh.get_worksheet(0)
            worksheet.resize(rows=totaldefrows + 1, cols=9)
            worksheet.freeze(rows=1)
            worksheet.sort((6, 'des'))
            worksheet.format('1:1', {'textFormat': {'bold': True}})
            rule1 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('D2:D', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Covert']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule2 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('D2:D', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Arcane']),
                    format=CellFormat(backgroundColor=Color(1,0,0))
                )
            )
            rule3 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('D2:D', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Fortress']),
                    format=CellFormat(backgroundColor=Color(0,0,1))
                )
            )
            rule4 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('G2:G', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['40']),
                    format=CellFormat(backgroundColor=Color(0,1,0))
                )
            )
            rule5 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('G2:G', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['30']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule6 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('G2:G', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['20']),
                    format=CellFormat(backgroundColor=Color(0.392,0.584,0.929))
                )
            )
            rule7 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('A:I', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('CUSTOM_FORMULA', ['=$I1="Yes"']),
                    format=CellFormat(backgroundColor=Color(0.3,0.3,0.3))
                )
            )
            rules = get_conditional_format_rules(worksheet)
            rules.append(rule1)
            rules.append(rule2)
            rules.append(rule3)
            rules.append(rule4)
            rules.append(rule5)
            rules.append(rule6)
            rules.append(rule7)
            rules.save()
            link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
            await ctx.send('Finished! Link: ' + link)
            await ctx.send('---GETTING ALL OFFENSIVE config.ALLIANCES---')
            for offaa in offaaslist:
                args = 'id: {}'.format(offaa)
                alliancejson, return_val, _ = await execute_query('alliances', args, config.V3_API_KEY)
                if return_val >= 2:
                    await ctx.send('Page loading failed, please try again...')
                elif return_val == 1 or len(alliancejson) == 0:
                    await ctx.send('Alliance ID ' + str(defaa) + ' is not a valid alliance.')
                elif return_val == 0:
                    alliancejson = alliancejson[0]
                    await createblankfile('offspy.csv')
                    with open('offspy.csv', mode='w', newline='') as csvfile:
                        nations = csv.writer(csvfile, delimiter=',')
                        if not offheaderwritten:
                            nations.writerow(['Leader Name', 'Nation Name', 'Score', 'Spy Target 1', 'In Range?', 'Spy 1 Type', 'Spy Op Cost', 'Spy Target 2', 'In Range?', 'Spy 2 Type', 'Spy Op Cost'])
                            offheaderwritten = True
                        totaloffrows = len(alliancejson['nations']) + 1
                        aaname = alliancejson['name']
                        offaa = aaname
                        await ctx.send('Getting all spy counts in ' + aaname + ', this might take a little...')
                        tasks = []
                        for nation in alliancejson['nations']:
                            tasks.append(self.alliancespyoffhelper(nation, nations))
                        await asyncio.gather(*tasks)
                scopes = [
                    'https://www.googleapis.com/auth/spreadsheets',
                    'https://www.googleapis.com/auth/drive'
                ]
                credentials = Credentials.from_service_account_file(
                    'politics-and-war-302523-9e563382c400.json',
                    scopes=scopes
                )
                gc = gspread.authorize(credentials)
                sh = gc.create(offaa + ' Off Spy Sheet (Scraped ' + str(datetime.now()) + ')')
                sh.share(config.EMAIL, perm_type='anyone', role='writer')
                content = open('offspy.csv', 'r').read()
                gc.import_csv(sh.id, content)
                worksheet = sh.get_worksheet(0)
                worksheet.resize(rows=totaloffrows, cols=11)
                worksheet.freeze(rows=1)
                worksheet.sort((3, 'des'))
                worksheet.format('1:1', {'textFormat': {'bold': True}})
                body = {
                    'requests': [
                        {
                            'updateDimensionProperties': {
                                'properties': {
                                    'hiddenByUser': True,
                                },
                                'fields': 'hiddenByUser',
                                'range': {
                                    'sheetId': worksheet.id,
                                    'dimension': 'COLUMNS',
                                    'startIndex': 2,
                                    'endIndex': 3,
                                }
                            }
                        }
                    ]
                }
                sh.batch_update(body)
                link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
                await ctx.send('Finished! Link: ' + link)
                offheaderwritten = False

    async def offspysheethelper(self, nationid, nations, nation):
        leadername = nation['leader_name']
        nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "' + leadername + '")'
        nationname = nation['nation_name']
        nationnamelink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "' + nationname + '")'
        alliance = nation['alliance']['name']
        defwarpolicy = nation['war_policy'].title()
        spysat = 'Yes' if nation['spy_satellite'] else 'No'
        score = nation['score']
        numspies = nation['spies']
        nations.writerow([nationid, nationlink, nationnamelink, alliance, defwarpolicy, spysat, score, numspies])

    @commands.command()
    async def offspysheet(self, ctx, offaas=None):
        if offaas is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !offspysheet aaidlist.')
        else:
            offaaslist = [int(await removeaalink(aaid.strip())) for aaid in offaas.split(',')]
            await ctx.send('Getting alliances ' + str(offaaslist))
            offheaderwritten = False
            alloffaas = set()
            totaloffrows = 1
            await createblankfile('offspysheet.csv')
            with open('offspysheet.csv', mode='w', newline='') as csvfile:
                pagenum = 1
                hasMorePages = True
                while hasMorePages:
                    args = 'first: 500, vmode: false, page: {}, alliance_id: {}'.format(pagenum, offaaslist)
                    nationsjson, return_val, hasMorePages = await execute_query('nations', args, config.V3_API_KEY)
                    if return_val >= 2:
                        await ctx.send('Loading failed. Usually this means the API is having issues, please try running the command again.')
                        return
                    elif return_val == 1 or len(nationsjson) == 0:
                        await ctx.send('Not a valid alliance or list of alliances.')
                        return
                    elif return_val == 0:
                        nations = csv.writer(csvfile, delimiter=',')
                        if not offheaderwritten:
                            nations.writerow(['Nation ID', 'Leader Name', 'Nation Name', 'Alliance', 'Policy', 'Spy Sat?', 'Score', 'Spies'])
                            offheaderwritten = True
                        tasks = []
                        for nation in nationsjson:
                            if nation['alliance_position'] != 'APPLICANT':
                                if nation['alliance'] is not None:
                                    alloffaas.add(nation['alliance']['name'])
                                totaloffrows += 1
                                tasks.append(self.offspysheethelper(nation['id'], nations, nation))
                        await asyncio.gather(*tasks)
                        if hasMorePages:
                            pagenum += 1
                if alloffaas:
                    await ctx.send('Getting offensive spy info in ' + ','.join(alloffaas) + ', this might take a little...')
            if alloffaas == set():
                return
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            credentials = Credentials.from_service_account_file(
                'politics-and-war-302523-9e563382c400.json',
                scopes=scopes
            )
            gc = gspread.authorize(credentials)
            sh = gc.create(','.join(alloffaas) + ' Off Spy Sheet (Scraped ' + str(datetime.now()) + ')')
            sh.share(config.EMAIL, perm_type='anyone', role='writer')
            content = open('offspysheet.csv', 'r').read()
            gc.import_csv(sh.id, content)
            worksheet = sh.get_worksheet(0)
            worksheet.resize(rows=totaloffrows, cols=8)
            worksheet.freeze(rows=1)
            worksheet.sort((7, 'des'))
            worksheet.format('1:1', {'textFormat': {'bold': True}})
            rule1 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('E2:E', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Covert']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule2 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('E2:E', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Arcane']),
                    format=CellFormat(backgroundColor=Color(1,0,0))
                )
            )
            rule3 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('E2:E', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Fortress']),
                    format=CellFormat(backgroundColor=Color(0,0,1))
                )
            )
            rule4 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('H2:H', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['40']),
                    format=CellFormat(backgroundColor=Color(0,1,0))
                )
            )
            rule5 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('H2:H', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['30']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule6 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('H2:H', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['20']),
                    format=CellFormat(backgroundColor=Color(0.392,0.584,0.929))
                )
            )
            rules = get_conditional_format_rules(worksheet)
            rules.append(rule1)
            rules.append(rule2)
            rules.append(rule3)
            rules.append(rule4)
            rules.append(rule5)
            rules.append(rule6)
            rules.save()
            link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
            await ctx.send('Finished! Link: ' + link)

    async def defspysheethelper(self, nationid, nations, nation):
        nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "Link")'
        score = nation['score']
        alliance = nation['alliance']['name']
        lastactive = round((datetime.now(timezone.utc).replace(tzinfo=None) - datetime.strptime(nation['last_active'], '%Y-%m-%dT%H:%M:%S+00:00')).total_seconds() / 60 / 60 / 24, 2)
        defwarpolicy = nation['war_policy'].title()
        spysat = 'Yes' if nation['spy_satellite'] else 'No'
        tanks = nation['tanks']
        planes = nation['aircraft']
        missiles = nation['missiles']
        nukes = nation['nukes']
        tanklink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "Sabotage Tanks")'
        airlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "Sabotage Aircraft")'
        missilelink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "Sabotage Missile")'
        nukelink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "Sabotage Nuke")'
        nationname = nation['nation_name']
        spylink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "Assassinate Spies")'
        lowerspybd = int(float(score) * 4 / 10)
        upperspybd = int(float(score) * 10 / 4)
        numspies = nation['spies']
        nations.writerow([alliance, lastactive, defwarpolicy, spysat, tanks, planes, missiles, nukes, nationlink, tanklink, airlink, missilelink, nukelink, nationname, nationid, spylink, lowerspybd, upperspybd, numspies])

    @commands.command()
    async def defspysheet(self, ctx, aaidlist=None, lowrange=0, highrange=999999):
        if aaidlist is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !defspysheet aaidlist.')
        else:
            aalist = [int(await removeaalink(aaid.strip())) for aaid in aaidlist.split(',')]
            await ctx.send('Getting alliances ' + str(aalist))
            headerwritten = False
            allaas = set()
            totalrows = 1
            await createblankfile('defspysheet.csv')
            with open('defspysheet.csv', mode='w', newline='') as csvfile:
                pagenum = 1
                hasMorePages = True
                while hasMorePages:
                    args = 'first: 500, vmode: false, page: {}, min_score: {}, max_score: {}, alliance_id: {}'.format(pagenum, lowrange, highrange, aalist)
                    nationsjson, return_val, hasMorePages = await execute_query('nations', args, config.V3_API_KEY)
                    if return_val >= 2:
                        await ctx.send('Loading failed. Usually this means the API is having issues, please try running the command again.')
                        return
                    elif return_val == 1 or len(nationsjson) == 0:
                        await ctx.send('Not a valid alliance or list of alliances.')
                        return
                    elif return_val == 0:
                        nations = csv.writer(csvfile, delimiter=',')
                        if not headerwritten:
                            nations.writerow(['Alliance', 'Last Active', 'Policy', 'Spy Sat?', 'Tanks', 'Planes', 'Missiles', 'Nukes', 'Link', 'Tank Link', 'Air Link', 'Missile Link', 'Nuke Link', 'Name', 'Nation ID', 'Spy Link', 'Lower Spy Bd', 'Upper Spy Bd', 'Spies'])
                            headerwritten = True
                        tasks = []
                        for nation in nationsjson:
                            if nation['alliance_position'] != 'APPLICANT':
                                if nation['alliance'] is not None:
                                    allaas.add(nation['alliance']['name'])
                                totalrows += 1
                                tasks.append(self.defspysheethelper(nation['id'], nations, nation))
                        await asyncio.gather(*tasks)
                        if hasMorePages:
                            pagenum += 1
                if allaas:
                    await ctx.send('Getting defensive spy info in ' + ','.join(allaas) + ', this might take a little...')
            if allaas == set():
                return
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            credentials = Credentials.from_service_account_file(
                'politics-and-war-302523-9e563382c400.json',
                scopes=scopes
            )
            gc = gspread.authorize(credentials)
            sh = gc.create(','.join(allaas) + ' Def Spy Sheet (Scraped ' + str(datetime.now()) + ')')
            sh.share(config.EMAIL, perm_type='anyone', role='writer')
            content = open('defspysheet.csv', 'r').read()
            gc.import_csv(sh.id, content)
            worksheet = sh.get_worksheet(0)
            worksheet.resize(rows=totalrows, cols=19)
            worksheet.freeze(rows=1)
            worksheet.sort((18, 'des'))
            worksheet.format('1:1', {'textFormat': {'bold': True}})
            rule1 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('C2:C', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Covert']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule2 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('C2:C', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Arcane']),
                    format=CellFormat(backgroundColor=Color(1,0,0))
                )
            )
            rule3 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('C2:C', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['Fortress']),
                    format=CellFormat(backgroundColor=Color(0,0,1))
                )
            )
            rule4 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('G2:G', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['1']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule5 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('H2:H', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['1']),
                    format=CellFormat(backgroundColor=Color(1,0,0))
                )
            )
            rule6 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('S2:S', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['40']),
                    format=CellFormat(backgroundColor=Color(0,1,0))
                )
            )
            rule7 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('S2:S', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['30']),
                    format=CellFormat(backgroundColor=Color(1,1,0))
                )
            )
            rule8 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('S2:S', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('NUMBER_GREATER_THAN_EQ', ['20']),
                    format=CellFormat(backgroundColor=Color(0.392,0.584,0.929))
                )
            )
            rules = get_conditional_format_rules(worksheet)
            rules.append(rule1)
            rules.append(rule2)
            rules.append(rule3)
            rules.append(rule4)
            rules.append(rule5)
            rules.append(rule6)
            rules.append(rule7)
            rules.append(rule8)
            rules.save()
            link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
            await ctx.send('Finished! Link: ' + link)

    async def alliancewarshelper(self, war, wars, aaname):
        n1nationid = war['att_id']
        n2nationid = war['def_id']
        n1aa = war['attacker']['alliance']['name'] if war['attacker']['alliance'] is not None else 'None'
        n1nation = war['attacker']['nation_name']
        n1name = war['attacker']['leader_name']
        n1soldiers = war['attacker']['soldiers']
        n1tanks = war['attacker']['tanks']
        n1planes = war['attacker']['aircraft']
        n1ships = war['attacker']['ships']
        n1missiles = war['attacker']['missiles']
        n1nukes = war['attacker']['nukes']
        n2aa = war['defender']['alliance']['name'] if war['defender']['alliance'] is not None else 'None'
        n2nation = war['defender']['nation_name']
        n2name = war['defender']['leader_name']
        n2soldiers = war['defender']['soldiers']
        n2tanks = war['defender']['tanks']
        n2planes = war['defender']['aircraft']
        n2ships = war['defender']['ships']
        n2missiles = war['defender']['missiles']
        n2nukes = war['defender']['nukes']
        if aaname == n1aa:
            status = "Off"
            allyid = war['attacker']['id']
            allynation = n1nation
            allyname = n1name
            enemyid = war['defender']['id']
            enemynation = n2nation
            enemyname = n2name
            enemyalliance = n2aa
            allylink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(allyid) + '", "Link")'
            enemylink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(enemyid) + '", "Link")'
            allysoldiers = n1soldiers
            allytanks = n1tanks
            allyplanes = n1planes
            allyships = n1ships
            allymissiles = n1missiles
            allynukes = n1nukes
            enemysoldiers = n2soldiers
            enemytanks = n2tanks
            enemyplanes = n2planes
            enemyships = n2ships
            enemymissiles = n2missiles
            enemynukes = n2nukes
            allyres = war['att_resistance']
            enemyres = war['def_resistance']
            allymaps = war['att_points']
            enemymaps = war['def_points']
            turnsleft = war['turns_left']
        elif aaname == n2aa:
            status = "Def"
            allyid = war['defender']['id']
            allynation = n2nation
            allyname = n2name
            enemyid = war['attacker']['id']
            enemynation = n1nation
            enemyname = n1name
            enemyalliance = n1aa
            allylink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(allyid) + '", "Link")'
            enemylink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(enemyid) + '", "Link")'
            allysoldiers = n2soldiers
            allytanks = n2tanks
            allyplanes = n2planes
            allyships = n2ships
            allymissiles = n2missiles
            allynukes = n2nukes
            enemysoldiers = n1soldiers
            enemytanks = n1tanks
            enemyplanes = n1planes
            enemyships = n1ships
            enemymissiles = n1missiles
            enemynukes = n1nukes
            allyres = war['def_resistance']
            enemyres = war['att_resistance']
            allymaps = war['def_points']
            enemymaps = war['att_points']
            turnsleft = war['turns_left']
        wars.writerow([allylink, enemylink, allyid, status, allyname, enemyid, enemynation, enemyname, enemyalliance, allysoldiers, allytanks, allyplanes, allyships, enemysoldiers, enemytanks, enemyplanes, enemyships, enemymissiles, enemynukes, allyres, enemyres, allymaps, enemymaps, turnsleft])

    @commands.command()
    async def alliancewars(self, ctx, aaidlist=','.join(config.ALLIANCES)):
        aalist = [await removeaalink(aaid.strip()) for aaid in aaidlist.split(',')]
        headerwritten = False
        totalrows = 1
        allaas = ''
        await createblankfile('alliancewars.csv')
        with open('alliancewars.csv', mode='w', newline='') as csvfile:
            for aaid in aalist:
                aaname = None
                args = 'id: {}'.format(aaid)
                alliancejson, return_val, _ = await execute_query('alliances', args, config.V3_API_KEY)
                if return_val >= 2:
                    await ctx.send('Page loading failed, please try again...')
                elif return_val == 1 or len(alliancejson) == 0:
                    await ctx.send('Not a valid alliance ID, please try again.')
                elif return_val == 0:
                    aaname = alliancejson[0]['name']
                    if allaas == '':
                        allaas = aaname
                    else:
                        allaas += ',' + aaname
                    args = 'alliance_id: {}, active: true'.format(aaid)
                    alliancejson, return_val, _ = await execute_query('wars', args, config.V3_API_KEY)
                    if return_val == 0:
                        wars = csv.writer(csvfile, delimiter=',')
                        if not headerwritten:
                            wars.writerow(['AA Link', 'Enemy Link', 'AA ID', 'Off/Def', 'AA Name', 'Enemy ID', 'Enemy Nation', 'Enemy Name', 'Enemy Alliance', 'AA Soldiers', 'AA Tanks', 'AA Planes', 'AA Ships', 'Enemy Soldiers', 'Enemy Tanks', 'Enemy Planes', 'Enemy Ships', 'Enemy Missiles', 'Enemy Nukes', 'AA Res', 'Enemy Res', 'AA MAPs', 'Enemy MAPs', 'Turns Left'])
                            headerwritten = True
                        await ctx.send('Getting all wars in ' + aaname + ', this might take a little...')
                        for war in alliancejson:
                            if not ((int(war['att_alliance_id']) == int(aaid) and war['att_alliance_position'] == 'APPLICANT') or (int(war['def_alliance_id']) == int(aaid) and war['def_alliance_position'] == 'APPLICANT')):
                                totalrows += 1
                                await self.alliancewarshelper(war, wars, aaname)
        if totalrows == 1:
            await ctx.send('No alliance wars!')
            return
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]
        credentials = Credentials.from_service_account_file(
            'politics-and-war-302523-9e563382c400.json',
            scopes=scopes
        )
        gc = gspread.authorize(credentials)
        sh = gc.create(allaas + ' Wars Sheet (Scraped ' + str(datetime.now()) + ')')
        sh.share(config.EMAIL, perm_type='anyone', role='writer')
        content = open('alliancewars.csv', 'r').read()
        gc.import_csv(sh.id, content)
        worksheet = sh.get_worksheet(0)
        worksheet.resize(rows=totalrows, cols=24)
        worksheet.freeze(rows=1)
        worksheet.sort((5, 'asc'), range='A2:X' + str(totalrows))
        worksheet.sort((4, 'asc'), range='A2:X' + str(totalrows))
        worksheet.format('1:1', {'textFormat': {'bold': True}})
        worksheet.format('B:B', {'borders': {'right': {'style': 'SOLID_THICK'}}})
        worksheet.format('E:E', {'borders': {'right': {'style': 'SOLID_THICK'}}})
        worksheet.format('I:I', {'borders': {'right': {'style': 'SOLID_THICK'}}})
        worksheet.format('M:M', {'borders': {'right': {'style': 'SOLID_THICK'}}})
        worksheet.format('S:S', {'borders': {'right': {'style': 'SOLID_THICK'}}})
        worksheet.format('U:U', {'borders': {'right': {'style': 'SOLID_THICK'}}})
        worksheet.format('W:W', {'borders': {'right': {'style': 'SOLID_THICK'}}})
        rule1 = ConditionalFormatRule(
            ranges=[GridRange.from_a1_range('T2:T', worksheet)],
            booleanRule=BooleanRule(
                condition=BooleanCondition('NUMBER_LESS_THAN_EQ', ['42']),
                format=CellFormat(backgroundColor=Color(0,1,0))
            )
        )
        rule2 = ConditionalFormatRule(
            ranges=[GridRange.from_a1_range('A:X', worksheet)],
            booleanRule=BooleanRule(
                condition=BooleanCondition('CUSTOM_FORMULA', ['=$D1="Def"']),
                format=CellFormat(backgroundColor=Color(0.878,0.4,0.4))
            )
        )
        rules = get_conditional_format_rules(worksheet)
        rules.append(rule1)
        rules.append(rule2)
        rules.save()
        link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
        await ctx.send('Finished! Link: ' + link)

    async def defwarshelper(self, nationid, wars, warsjson):
        slot1 = slot2 = slot3 = ""
        userjson = warsjson['attacker']
        nationname = userjson['nation_name']
        leadername = userjson['leader_name']
        link = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "' + leadername + '")'
        score = userjson['score']
        cities = userjson['num_cities']
        soldiers = userjson['soldiers']
        tanks = userjson['tanks']
        planes = userjson['aircraft']
        ships = userjson['ships']
        if userjson['advanced_pirate_economy']:
            offwarslots = "7"
        elif userjson['pirate_economy']:
            offwarslots = "6"
        else:
            offwarslots = "5"
        ow = str(userjson['offensive_wars_count']) + '/' + str(offwarslots)
        dw = str(userjson['defensive_wars_count']) + '/3'
        maxdefense = round(float(score) * 4 / 3)
        args = 'defid: {}, active: true'.format(nationid)
        warsjson, return_val, _ = await execute_query('wars', args, config.V3_API_KEY)
        if return_val == 0:
            if len(warsjson) >= 1:
                slot1 = warsjson[0]['attacker']['leader_name']
            if len(warsjson) >= 2:
                slot2 = warsjson[1]['attacker']['leader_name']
            if  len(warsjson) >= 3:
                slot3 = warsjson[2]['attacker']['leader_name']
            wars.writerow([nationname, link, score, cities, soldiers, tanks, planes, ships, ow, dw, maxdefense, slot1, slot2, slot3])

    @commands.command()
    async def defwars(self, ctx, aaidlist=','.join(config.ALLIANCES)):
        aalist = [await removeaalink(aaid.strip()) for aaid in aaidlist.split(',')]
        aanames = ''
        attackingnations = []
        warsjsons = []
        totalrows = 0
        await createblankfile('defwars.csv')
        with open('defwars.csv', mode='w', newline='') as csvfile:
            for aaid in aalist:
                args = 'id: {}'.format(aaid)
                alliancejson, return_val, _ = await execute_query('alliances', args, config.V3_API_KEY)
                if return_val >= 2:
                    await ctx.send('Page loading failed, please try again...')
                elif return_val == 1 or len(alliancejson) == 0:
                    await ctx.send('Not a valid alliance ID, please try again.')
                elif return_val == 0:
                    aaname = alliancejson[0]['name']
                    if aanames == '':
                        aanames = aaname
                    else:
                        aanames += ',' + aaname
                    await ctx.send('Getting template for defensive wars in ' + aaname + ', this might take a little...')
                    args = 'alliance_id: {}, active: true'.format(aaid)
                    warsjson, return_val, _ = await execute_query('wars', args, config.V3_API_KEY)
                    if return_val == 0:
                        for war in warsjson:
                            isdefender = int(war['def_alliance_id']) == int(aaid) and war['def_alliance_position'] != 'APPLICANT'
                            if isdefender and war['att_id'] not in attackingnations:
                                attackingnations.append(war['att_id'])
                                warsjsons.append(war)
            wars = csv.writer(csvfile, delimiter=',')
            wars.writerow(['Nation Name', 'Link', 'Score', 'Cities', 'Soldiers', 'Tanks', 'Planes', 'Ships', 'O/W', 'D/W', 'Max Defense', 'Slot 1', 'Slot 2', 'Slot 3'])
            tasks = []
            for i, nationid in enumerate(attackingnations):
                totalrows += 1
                tasks.append(self.defwarshelper(nationid, wars, warsjsons[i]))
            await asyncio.gather(*tasks)
        if totalrows > 0:
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            credentials = Credentials.from_service_account_file(
                'politics-and-war-302523-9e563382c400.json',
                scopes=scopes
            )
            gc = gspread.authorize(credentials)
            sh = gc.create(aanames + ' Wars Sheet (Scraped ' + str(datetime.now()) + ')')
            sh.share(config.EMAIL, perm_type='anyone', role='writer')
            content = open('defwars.csv', 'r').read()
            gc.import_csv(sh.id, content)
            worksheet = sh.get_worksheet(0)
            worksheet.resize(rows=totalrows + 1, cols=14)
            worksheet.freeze(rows=1)
            worksheet.sort((3, 'des'))
            worksheet.format('1:1', {'textFormat': {'bold': True}})
            link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
            await ctx.send('Finished! Link: ' + link)
        else:
            await ctx.send('No defensive wars!')

    @commands.command()
    async def infra(self, ctx, nationscore=None, mininfra=3000, targetaas=None):
        if nationscore is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !infra [nationscore] (mininfra) (aaidlist/aalinklist).')
        elif not str(nationscore).isnumeric() or not str(mininfra).isnumeric():
            await ctx.send('Not a valid nation score or infra level.')
        else:
            aaids = [int(await removeaalink(aaid.strip())) for aaid in targetaas.split(',')] if not targetaas is None else None
            await ctx.send('Getting all cities above ' + str(mininfra) + ' infra in range, this might take a little...')
            lowrange = int(nationscore) * 3/4
            highrange = int(nationscore) * 5/2
            totalrows = 1
            pagenum = 1
            hasMorePages = True
            await createblankfile('cities.csv')
            with open('cities.csv', mode='w', newline='') as csvfile:
                cities = csv.writer(csvfile, delimiter=',')
                cities.writerow(['Nation Link', 'Nation', 'Alliance', 'Score', 'War Policy', 'Largest City Infra', 'Land', 'Second Largest City Infra', 'Land', 'ID?', 'VDS?', 'Open Slots'])
                while hasMorePages:
                    args = 'first: 500, vmode: false, page: {}, min_score: {}, max_score: {}'.format(pagenum, lowrange, highrange)
                    if aaids != None:
                        args += ', alliance_id: {}'.format(str(aaids))
                    nationsjson, return_val, hasMorePages = await execute_query('nations', args, config.V3_API_KEY)
                    if return_val >= 2:
                        await ctx.send('Page loading failed, please try again...')
                    elif return_val == 1 or len(nationsjson) == 0:
                        await ctx.send('No matching nations!')
                    elif return_val == 0:
                        for nation in nationsjson:
                            nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nation['id']) + '", "Link")'
                            nationname = nation['nation_name']
                            alliance = nation['alliance']['name'] if nation['alliance'] is not None else 'None'
                            score = nation['score']
                            war_policy = nation['war_policy'].capitalize()
                            has_id = 'Yes' if nation['iron_dome'] else 'No'
                            has_vds = 'Yes' if nation['vital_defense_system'] else 'No'
                            openslots = 3
                            for war in nation['wars']:
                                if str(war['att_id']) != str(nation['id']):
                                    openslots -= 1
                            largestcityinfra = 0
                            largestcityland = 0
                            secondlargestcityinfra = 0
                            secondlargestcityland = 0
                            for city in nation['cities']:
                                if city['infrastructure'] > largestcityinfra:
                                    secondlargestcityinfra = largestcityinfra
                                    secondlargestcityland = largestcityland
                                    largestcityinfra = city['infrastructure']
                                    largestcityland = city['land']
                                elif city['infrastructure'] == largestcityinfra:
                                    if city['land'] >= largestcityland:
                                        secondlargestcityinfra = largestcityinfra
                                        secondlargestcityland = largestcityland
                                        largestcityland = city['land']
                                    elif city['infrastructure'] > secondlargestcityinfra:
                                        secondlargestcityinfra = city['infrastructure']
                                        secondlargestcityland = city['land']
                                    elif city['infrastructure'] == secondlargestcityinfra:
                                        secondlargestcityland = max(secondlargestcityland, city['land'])
                                elif city['infrastructure'] > secondlargestcityinfra:
                                    secondlargestcityinfra = city['infrastructure']
                                    secondlargestcityland = city['land']
                                elif city['infrastructure'] == secondlargestcityinfra:
                                    secondlargestcityland = max(secondlargestcityland, city['land'])
                            if largestcityinfra >= mininfra:
                                cities.writerow([nationlink, nationname, alliance, score, war_policy, largestcityinfra, largestcityland, secondlargestcityinfra, secondlargestcityland, has_id, has_vds, openslots])
                                totalrows += 1
                        if hasMorePages:
                            pagenum += 1
            if totalrows == 1:
                await ctx.send('No matching nations!')
                return
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            credentials = Credentials.from_service_account_file(
                'politics-and-war-302523-9e563382c400.json',
                scopes=scopes
            )
            gc = gspread.authorize(credentials)
            sh = gc.create('City Sheet (Scraped ' + str(datetime.now()) + ')')
            sh.share(config.EMAIL, perm_type='anyone', role='writer')
            content = open('cities.csv', 'r').read()
            gc.import_csv(sh.id, content)
            worksheet = sh.get_worksheet(0)
            worksheet.freeze(rows=1)
            worksheet.resize(rows=totalrows, cols=12)
            worksheet.sort((9, 'des'))
            worksheet.sort((7, 'des'))
            worksheet.sort((8, 'des'))
            worksheet.sort((6, 'des'))
            worksheet.format('1:1', {'textFormat': {'bold': True}})
            link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
            await ctx.send('Finished! Link: ' + link)

    @commands.command()
    async def raid(self, ctx, nationscore=None):
        if nationscore is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !raid [nationscore].')
        else:
            nationscore = nationscore.replace(',', '')
            try:
                float(nationscore)
            except ValueError:
                await ctx.send('Not a valid nation score.')
            await ctx.send('Getting all raidable nations in range, this might take a little...')
            lowrange = float(nationscore) * 3/4
            highrange = float(nationscore) * 5/2
            totalrows = 1
            pagenum = 1
            hasMorePages = True
            await createblankfile('raid.csv')
            with open('raid.csv', mode='w', newline='') as csvfile:
                raids = csv.writer(csvfile, delimiter=',')
                raids.writerow(['Nation Link', 'Nation ID', 'Nation', 'Cities', 'Infra/City', 'Color', 'Alliance', 'Applicant?', 'Score', 'Last Active', 'VM Turns', 'Beige Turns', 'Slots', 'Soldiers', 'Tanks', 'Planes', 'Ships'])
                while hasMorePages:
                    args = 'first: 500, page: {}, min_score: {}, max_score: {}'.format(pagenum, lowrange, highrange)
                    nationsjson, return_val, hasMorePages = await execute_query('nations', args, config.V3_API_KEY)
                    if return_val >= 2:
                        await ctx.send('Page loading failed, please try again...')
                    elif return_val == 1 or len(nationsjson) == 0:
                        await ctx.send('No matching nations!')
                    elif return_val == 0:
                        for nation in nationsjson:
                            nationid = str(nation['id'])
                            nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + nationid + '", "Link")'
                            nationname = nation['nation_name']
                            cities = nation['num_cities']
                            totalinfra = 0
                            for city in nation['cities']:
                                totalinfra += city['infrastructure']
                            avginfra = round(totalinfra / cities)
                            color = nation['color']
                            alliance = nation['alliance']['name'] if nation['alliance'] is not None else 'None'
                            isapplicant = 'Yes' if nation['alliance_position'] == 'APPLICANT' else 'No'
                            score = nation['score']
                            lastactive = (datetime.now(timezone.utc).replace(tzinfo=None) - datetime.strptime(nation['last_active'], '%Y-%m-%dT%H:%M:%S+00:00')).total_seconds() / 60 / 60 / 24
                            vmturns = nation['vacation_mode_turns']
                            beigeturns = nation['beige_turns']
                            defslots = 3
                            for war in nation['wars']:
                                if nationid != str(war['att_id']):
                                    defslots -= 1
                            soldiers = nation['soldiers']
                            tanks = nation['tanks']
                            planes = nation['aircraft']
                            ships = nation['ships']
                            if defslots > 0 and vmturns < 60 and beigeturns < 60 and (lastactive >= 0.75 or color == 'gray' or color == 'beige') and (1.75 * soldiers + 40 * tanks <= 100000 * 1.75 / 2 or ships < 15 or lastactive >= 14):
                                raids.writerow([nationlink, nationid, nationname, cities, avginfra, color, alliance, isapplicant, score, lastactive, vmturns, beigeturns, defslots, soldiers, tanks, planes, ships])
                                totalrows += 1
                        if hasMorePages:
                            pagenum += 1
            if totalrows == 1:
                return
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            credentials = Credentials.from_service_account_file(
                'politics-and-war-302523-9e563382c400.json',
                scopes=scopes
            )
            gc = gspread.authorize(credentials)
            sh = gc.create('Raid Sheet (Scraped ' + str(datetime.now()) + ')')
            sh.share(config.EMAIL, perm_type='anyone', role='writer')
            content = open('raid.csv', 'r').read()
            gc.import_csv(sh.id, content)
            worksheet = sh.get_worksheet(0)
            worksheet.freeze(rows=1)
            worksheet.resize(rows=totalrows, cols=17)
            worksheet.sort((9, 'des'))
            worksheet.format('1:1', {'textFormat': {'bold': True}})
            link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
            await ctx.send('Finished! Link: ' + link)

    @commands.command()
    async def getpolicy(self, ctx, policyname=None, aalist=None):
        policyname = policyname.lower()
        aaids = [int(await removeaalink(aaid.strip())) for aaid in aalist.split(',')] if not aalist is None else None
        totalnations = 0
        policy_list = ['attrition', 'turtle', 'blitzkrieg', 'fortress', 'moneybags', 'pirate', 'tactician', 'guardian', 'covert', 'arcane']
        if policyname is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !getpolicy [policy] (aaidlist/aalinklist).')
        elif policyname not in policy_list:
            await ctx.send('Not a valid war policy.')
        else:
            await ctx.send('Getting everyone on the policy ' + str(policyname).upper() + ', this might take a little...')
            args = 'alliance_id: {}'.format(aaids)
            nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
            if return_val >= 2:
                await ctx.send('Page loading failed, please try again...')
            elif return_val == 1 or len(nationsjson) == 0:
                await ctx.send('Alliances not found!')
            elif return_val == 0:
                await createblankfile('policy_nations.csv')
                with open('policy_nations.csv', mode='w', newline='') as csvfile:
                    policy_nations = csv.writer(csvfile, delimiter=',')
                    policy_nations.writerow(['Nation Link', 'Nation', 'Leader', 'Alliance', 'Score', 'Tank Count', 'Lower Spy Range', 'Upper Spy Range'])
                    for nationjson in nationsjson:
                        nationid = nationjson['id']
                        nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "Link")'
                        nation = nationjson['nation_name']
                        leader = nationjson['leader_name']
                        alliance = nationjson['alliance']['name']
                        score = nationjson['score']
                        tanks = nationjson['tanks']
                        policy = nationjson['war_policy'].lower()
                        lowerspyrange = round(4 / 10 * float(score))
                        upperspyrange = round(10 / 4 * float(score))
                        if policy == policyname:
                            totalnations += 1
                            policy_nations.writerow([nationlink, nation, leader, alliance, score, tanks, lowerspyrange, upperspyrange])
                if totalnations == 0:
                    await ctx.send('No nations in these alliances with the policy!')
                    return
                scopes = [
                    'https://www.googleapis.com/auth/spreadsheets',
                    'https://www.googleapis.com/auth/drive'
                ]
                credentials = Credentials.from_service_account_file(
                    'politics-and-war-302523-9e563382c400.json',
                    scopes=scopes
                )
                gc = gspread.authorize(credentials)
                sh = gc.create('Nations With ' + str(policyname).capitalize() + ' Sheet (Scraped ' + str(datetime.now()) + ')')
                sh.share(config.EMAIL, perm_type='anyone', role='writer')
                content = open('policy_nations.csv', 'r').read()
                gc.import_csv(sh.id, content)
                worksheet = sh.get_worksheet(0)
                worksheet.freeze(rows=1)
                worksheet.sort((5, 'des'))
                worksheet.resize(rows=totalnations + 1, cols=8)
                worksheet.format('1:1', {'textFormat': {'bold': True}})
                link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
                await ctx.send('Finished! Link: ' + link)

    @commands.command()
    async def topcities(self, ctx, numdays=None):
        if numdays is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !topcities [days].')
        elif not str(numdays).isnumeric():
            await ctx.send('Not a valid number of days.')
        else:
            await ctx.send('Ranking everyone created in the past ' + str(numdays) + ' days\' cities, this might take a little...')
            days_ago = datetime.now() - timedelta(days=int(numdays))
            created_after = days_ago.strftime('%Y-%m-%d %H:%M:%S')
            args = 'first: 150, created_after: "{}", orderBy: {{column: CITIES, order: DESC}}'.format(created_after)
            nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
            if return_val >= 2:
                await ctx.send('Page loading failed, please try again...')
            elif return_val == 1 or len(nationsjson) == 0:
                await ctx.send('No nations found in this range!')
            elif return_val == 0:
                await createblankfile('topcities.csv')
                with open('topcities.csv', mode='w', newline='') as csvfile:
                    topcities = csv.writer(csvfile, delimiter=',')
                    topcities.writerow(['Nation Link', 'Nation', 'Leader', 'Age', 'Cities'])
                    for nationjson in nationsjson:
                        nationid = nationjson['id']
                        nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "Link")'
                        nation = nationjson['nation_name']
                        leader = nationjson['leader_name']
                        age = (datetime.now() - datetime.strptime(nationjson['date'], '%Y-%m-%dT%H:%M:%S+00:00')).days
                        cities = nationjson['num_cities']
                        topcities.writerow([nationlink, nation, leader, age, cities])
                scopes = [
                    'https://www.googleapis.com/auth/spreadsheets',
                    'https://www.googleapis.com/auth/drive'
                ]
                credentials = Credentials.from_service_account_file(
                    'politics-and-war-302523-9e563382c400.json',
                    scopes=scopes
                )
                gc = gspread.authorize(credentials)
                sh = gc.create('Top ' + str(numdays) + '-Day City Ranking Sheet (Scraped ' + str(datetime.now()) + ')')
                sh.share(config.EMAIL, perm_type='anyone', role='writer')
                content = open('topcities.csv', 'r').read()
                gc.import_csv(sh.id, content)
                worksheet = sh.get_worksheet(0)
                worksheet.freeze(rows=1)
                worksheet.sort((4, 'asc'))
                worksheet.sort((5, 'des'))
                worksheet.resize(rows=101, cols=5)
                worksheet.format('1:1', {'textFormat': {'bold': True}})
                link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
                await ctx.send('Finished! Link: ' + link)

    @commands.command()
    async def decom(self, ctx, arg=None, targetscore=None):
        arg = await removelink(arg)
        targetscore = await removelink(targetscore)
        if arg is None or targetscore is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !decom [yourid/yourlink] [targetid/targetlink/targetscore].')
            return
        args = 'id: {}'.format(arg)
        userjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
        if return_val >= 2:
            await ctx.send('Page loading failed, please try again...')
            return
        elif return_val == 1 or len(userjson) == 0:
            await ctx.send('Nation ID ' + str(arg) + ' does not exist!')
            return
        userjson = userjson[0]
        args = 'id: {}'.format(targetscore)
        targetjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
        if return_val >= 2:
            await ctx.send('Page loading failed, please try again...')
            return
        elif return_val == 1 or len(targetjson) == 0:
            try:
                targetscore = float(targetscore)
                await ctx.send('Target set as nation score.')
            except Exception as e:
                await ctx.send('Invalid target score.')
                return
        else:
            await ctx.send('Target set as nation ID.')
            targetscore = round(float(targetjson[0]['score']), 2)
        score = round(float(userjson['score']), 2)
        tanks = int(userjson['tanks'])
        planes = int(userjson['aircraft'])
        ships = int(userjson['ships'])
        cities = int(userjson['num_cities'])
        tankscore = 0.025 * tanks
        planescore = 0.3 * planes
        shipscore = 1 * ships
        loweroff = round(targetscore * 2 / 5, 2)
        upperoff = round(targetscore * 4 / 3, 2)
        if score >= loweroff and score <= upperoff:
            await ctx.send('This score is in range already!')
        elif score < loweroff:
            await ctx.send('You need to build units for this lmao')
        elif upperoff + tankscore + shipscore < score:
            await ctx.send('Not in range, even with selling all ships + tanks. Maybe reconsider?')
        else:
            solutions = 'Here are a few ways to get within range:\n'
            if upperoff + shipscore >= score:
                remove_ships = math.ceil(score - upperoff)
                solutions += 'Only ships: Decom ' + str(remove_ships) + ' ships\n'
            elif upperoff + shipscore < score:
                remove_tanks = math.ceil((score - shipscore - upperoff) / 0.025)
                solutions += 'Max ships: Decom ' + str(ships) + ' ships and ' + str(remove_tanks) + ' tanks\n'
            if upperoff + planescore >= score:
                remove_planes = math.ceil((score - upperoff) / 0.3)
                solutions += 'Only planes: Decom ' + str(remove_planes) + ' planes\n'
            halfdailytankbuy = round(cities * 137.5)
            halfdailytankbuyscore = halfdailytankbuy * 0.025
            if upperoff + halfdailytankbuyscore >= score:
                remove_tanks = math.ceil((score - upperoff) / 0.025)
                solutions += 'Only tanks: Decom ' + str(remove_tanks) + ' tanks\n'
            elif upperoff + halfdailytankbuyscore + shipscore >= score:
                remove_ships = math.ceil(score - halfdailytankbuyscore - upperoff)
                solutions += 'Half daily buy tanks: Decom ' + str(remove_ships) + ' ships and ' + str(halfdailytankbuy) + ' tanks\n'
            await ctx.send(solutions)

    @commands.command()
    async def com(self, ctx, arg=None, targetscore=None):
        arg = await removelink(arg)
        targetscore = await removelink(targetscore)
        if arg is None or targetscore is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !com [yourid/yourlink] [targetid/targetlink/targetscore].')
            return
        args = 'id: {}'.format(arg)
        userjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
        if return_val >= 2:
            await ctx.send('Page loading failed, please try again...')
            return
        elif return_val == 1 or len(userjson) == 0:
            await ctx.send('Nation ID ' + str(arg) + ' does not exist!')
            return
        userjson = userjson[0]
        args = 'id: {}'.format(targetscore)
        targetjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
        if return_val >= 2:
            await ctx.send('Page loading failed, please try again...')
            return
        elif return_val == 1 or len(targetjson) == 0:
            try:
                targetscore = float(targetscore)
                await ctx.send('Target set as nation score.')
            except Exception as e:
                await ctx.send('Invalid target score.')
                return
        else:
            await ctx.send('Target set as nation ID.')
            targetscore = round(float(targetjson[0]['score']), 2)
        score = round(float(userjson['score']), 2)
        soldiers = int(userjson['soldiers'])
        tanks = int(userjson['tanks'])
        planes = int(userjson['aircraft'])
        ships = int(userjson['ships'])
        cities = int(userjson['num_cities'])
        tempremaining = [cities * 15000 - soldiers, cities * 1250 - tanks, cities * 75 - planes, cities * 15 - ships]
        baseunitscore = [0.0004, 0.025, 0.3, 1]
        remainingsoldierscore = baseunitscore[0] * tempremaining[0]
        remainingtankscore = baseunitscore[1] * tempremaining[1]
        remainingplanescore = baseunitscore[2] * tempremaining[2]
        remainingshipscore = baseunitscore[3] * tempremaining[3]
        dailybuy = [math.ceil(cities * 15000 / 3 * 1.1), math.ceil(cities * 1250 / 5 * 1.1), math.ceil(cities * 75 / 5 * 1.1), math.ceil(cities * 15 / 5 * 1.1)]
        dailybuyscore = [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
        for i in range(0, 5):
            for j in range(0, 4):
                if tempremaining[j] >= dailybuy[j]:
                    dailybuyscore[j][i] = dailybuy[j] * baseunitscore[j]
                    tempremaining[j] -= dailybuy[j]
                else:
                    dailybuyscore[j][i] = tempremaining[j] * baseunitscore[j]
                    tempremaining[j] = 0
        loweroff = round(targetscore * 2 / 5, 2)
        upperoff = round(targetscore * 4 / 3, 2)
        if score >= loweroff and score <= upperoff:
            await ctx.send('This score is in range already!')
        elif score > upperoff:
            await ctx.send('You need to decom units for this lmao')
        elif score + remainingsoldierscore + remainingtankscore + remainingplanescore + remainingshipscore < loweroff:
            await ctx.send('Not in range, even with buying max units. Maybe reconsider?')
        else:
            solutions = 'Here are a few ways to get within range:\n'
            # Soldiers only
            # Tanks only
            # Planes only
            # Ships only
            # Soldiers + tanks
            # Soldiers + planes
            # Soldiers + ships
            # Soldiers + tanks + planes
            # Soldiers + tanks + planes + ships
            needmorebuys = [True] * 9
            for i in range(0, 5):
                if score + sum(dailybuyscore[0][:i + 1]) >= loweroff and needmorebuys[0]:
                    add_soldiers = math.ceil((loweroff - score)/ baseunitscore[0])
                    needmorebuys[0] = False
                    solutions += str(i + 1) + ' days daily buy soldiers only: Com ' + str(add_soldiers) + ' soldiers\n'
                if score + sum(dailybuyscore[1][:i + 1]) >= loweroff and needmorebuys[1]:
                    add_tanks = math.ceil((loweroff - score)/ baseunitscore[1])
                    needmorebuys[1] = False
                    solutions += str(i + 1) + ' days daily buy tanks only: Com ' + str(add_tanks) + ' tanks\n'
                if score + sum(dailybuyscore[2][:i + 1]) >= loweroff and needmorebuys[2]:
                    add_planes = math.ceil((loweroff - score)/ baseunitscore[2])
                    needmorebuys[2] = False
                    solutions += str(i + 1) + ' days daily buy planes only: Com ' + str(add_planes) + ' planes\n'
                if score + sum(dailybuyscore[3][:i + 1]) >= loweroff and needmorebuys[3]:
                    add_ships = math.ceil((loweroff - score)/ baseunitscore[3])
                    needmorebuys[3] = False
                    solutions += str(i + 1) + ' days daily buy ships only: Com ' + str(add_ships) + ' ships\n'
                if needmorebuys[0] and score + sum(dailybuyscore[0][:i + 1]) + sum(dailybuyscore[1][:i + 1]) >= loweroff and needmorebuys[4]:
                    add_soldiers = math.ceil(sum(dailybuyscore[0][:i + 1]) / baseunitscore[0])
                    add_tanks = math.ceil((loweroff - score - add_soldiers * baseunitscore[0]) / baseunitscore[1])
                    needmorebuys[4] = False
                    solutions += str(i + 1) + ' days daily buy soldiers + tanks: Com ' + str(add_soldiers) + ' soldiers and ' + str(add_tanks) + ' tanks\n'
                if needmorebuys[0] and score + sum(dailybuyscore[0][:i + 1]) + sum(dailybuyscore[2][:i + 1]) >= loweroff and needmorebuys[1]:
                    add_soldiers = math.ceil(sum(dailybuyscore[0][:i + 1]) / baseunitscore[0])
                    add_planes = math.ceil((loweroff - score - add_soldiers * baseunitscore[0]) / baseunitscore[5])
                    needmorebuys[5] = False
                    solutions += str(i + 1) + ' days daily buy soldiers + planes: Com ' + str(add_soldiers) + ' soldiers and ' + str(add_planes) + ' planes\n'
                if needmorebuys[0] and score + sum(dailybuyscore[0][:i + 1]) + sum(dailybuyscore[3][:i + 1]) >= loweroff and needmorebuys[6]:
                    add_soldiers = math.ceil(sum(dailybuyscore[0][:i + 1]) / baseunitscore[0])
                    add_ships = math.ceil((loweroff - score - add_soldiers * baseunitscore[0]) / baseunitscore[3])
                    needmorebuys[6] = False
                    solutions += str(i + 1) + ' days daily buy soldiers + ships: Com ' + str(add_soldiers) + ' soldiers and ' + str(add_ships) + ' ships\n'
                if needmorebuys[0] and needmorebuys[5] and score + sum(dailybuyscore[0][:i + 1]) + sum(dailybuyscore[1][:i + 1]) + sum(dailybuyscore[2][:i + 1]) >= loweroff and needmorebuys[7]:
                    add_soldiers = math.ceil(sum(dailybuyscore[0][:i + 1]) / baseunitscore[0])
                    add_planes = math.ceil(sum(dailybuyscore[2][:i + 1]) / baseunitscore[2])
                    add_tanks = math.ceil((loweroff - score - add_soldiers * baseunitscore[0] - add_planes * baseunitscore[2]) / baseunitscore[1])
                    needmorebuys[7] = False
                    solutions += str(i + 1) + ' days daily buy soldiers + tanks + planes: Com ' + str(add_soldiers) + ' soldiers, ' + str(add_tanks) + ' tanks, and ' + str(add_planes) + ' planes\n'
                if needmorebuys[0] and needmorebuys[5] and needmorebuys[7] and score + sum(dailybuyscore[0][:i + 1]) + sum(dailybuyscore[1][:i + 1]) + sum(dailybuyscore[2][:i + 1]) + sum(dailybuyscore[3][:i + 1]) >= loweroff and needmorebuys[8]:
                    add_soldiers = math.ceil(sum(dailybuyscore[0][:i + 1]) / baseunitscore[0])
                    add_planes = math.ceil(sum(dailybuyscore[2][:i + 1]) / baseunitscore[2])
                    add_ships = math.ceil(sum(dailybuyscore[3][:i + 1]) / baseunitscore[3])
                    add_tanks = math.ceil((loweroff - score - add_soldiers * baseunitscore[0] - add_planes * baseunitscore[2] - add_ships * baseunitscore[3]) / baseunitscore[1])
                    needmorebuys[8] = False
                    solutions += str(i + 1) + ' days daily buy soldiers + tanks + planes + ships: Com ' + str(add_soldiers) + ' soldiers, ' + str(add_tanks) + ' tanks, ' + str(add_planes) + ' planes, and ' + str(add_ships) + ' ships\n'
            await ctx.send(solutions)

    @commands.command()
    async def decommmr(self, ctx, startingmmr=None, endingmmr=None, cities=None):
        if startingmmr is None or endingmmr is None or cities is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !decommmr [startingmmr] [endingmmr] [cities].')
        else:
            milpercity = [3000, 250, 15, 5]
            startingmil = list(str(startingmmr).replace('/', ''))
            startingmil = [milpercity[i] * int(startingmil[i]) * int(cities) for i in range(4)]
            endingmil = list(str(endingmmr).replace('/', ''))
            endingmil = [milpercity[i] * int(endingmil[i]) * int(cities) for i in range(4)]
            await ctx.send('You should be ending with ' + str(endingmil[0]) + ' soldiers, ' + str(endingmil[1]) + ' tanks, ' + str(endingmil[2]) + ' planes, and ' + str(endingmil[3]) + ' ships. This would require you to decom ' + str(startingmil[0] - endingmil[0]) + ' soldiers, ' + str(startingmil[1] - endingmil[1]) + ' tanks, ' + str(startingmil[2] - endingmil[2]) + ' planes, and ' + str(startingmil[3] - endingmil[3]) + ' ships.')

    @commands.command()
    async def hasproject(self, ctx, allianceid=None, project=None):
        allianceid = await removeaalink(allianceid)
        projlist = ['iron_works', 'bauxite_works', 'arms_stockpile', 'emergency_gasoline_reserve', 'mass_irrigation', 'international_trade_center', 'missile_launch_pad', 'nuclear_research_facility', 'iron_dome', 'vital_defense_system', 'central_intelligence_agency', 'center_for_civil_engineering', 'propaganda_bureau', 'uranium_enrichment_program', 'urban_planning', 'advanced_urban_planning', 'space_program', 'spy_satellite', 'moon_landing', 'pirate_economy', 'recyling_initiative', 'telecommunications_satellite', 'green_technologies', 'arable_land_agency', 'clinical_research_center', 'specialized_police_training_program', 'advanced_engineering_corps', 'government_support_agency', 'research_and_development_center', 'metropolitan_planning', 'military_salvage', 'fallout_shelter', 'activity_center', 'bureau_of_domestic_affairs', 'advanced_pirate_economy', 'mars_landing', 'surveillance_network', 'guiding_satellite', 'nuclear_launch_facility', 'military_research_center', 'military_doctrine']
        projlist = '\n'.join(['- ' + proj for proj in projlist])
        if allianceid == 'list':
            await ctx.send('List of valid projects:\n' + projlist.strip())
            return
        total_members = 0
        members_with_project = 0
        if allianceid is None or project is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !hasproject [aaid] [project].')
        elif not str(allianceid).isnumeric():
            await ctx.send('Not a valid alliance id.')
        else:
            project = project.lower()
            args = 'alliance_id: {}, first: 500, alliance_position: [2, 5]'.format(allianceid)
            nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
            if return_val >= 2:
                await ctx.send('Page loading failed, please try again...')
            elif return_val == 1 or len(nationsjson) == 0:
                await ctx.send('Alliance ID ' + str(allianceid) + ' does not exist!')
            elif return_val == 0:
                name = nationsjson[0]['alliance']['name']
                for nation in nationsjson:
                    total_members += 1
                    members_with_project += nation[project]
                await ctx.send(str(members_with_project) + '/' + str(total_members) + ' members in ' + name + ' have the project ' + project.replace('_', ' ').title())

    async def projectlisthelper(self, nationid, nations, nation):
        nationname = nation['nation_name']
        leadername = nation['leader_name']
        nationlink = '=HYPERLINK("https://politicsandwar.com/nation/id=' + str(nationid) + '", "' + nationname + '")'
        score = nation['score']
        cities = nation['num_cities']
        numprojects = nation['projects']
        projects = str(bin(int(nation['project_bits'])))[::-1].ljust(39, '0')
        row = [nationlink, nationname, leadername, score, cities, numprojects]
        for char in projects:
            if char == '1':
                row.append('✔️')
            else:
                row.append('❌')
        nations.writerow(row)

    @commands.command()
    async def projectlist(self, ctx, aaid=None):
        if aaid is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !projectlist aaid/link.')
        else:
            aaid = await removeaalink(aaid)
            headerwritten = False
            aaname = ''
            totalrows = 1
            await createblankfile('projectlist.csv')
            with open('projectlist.csv', mode='w', newline='', encoding='utf-8') as csvfile:
                args = 'alliance_id: {}'.format(aaid)
                nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
                if return_val >= 2:
                    await ctx.send('Page loading failed, please try again...')
                elif return_val == 1 or len(nationsjson) == 0:
                    await ctx.send('Alliance ID ' + str(aaid) + ' is not a valid alliance.')
                elif return_val == 0:
                    nations = csv.writer(csvfile, delimiter=',')
                    if not headerwritten:
                        nations.writerow(['Link', 'Nation', 'Leader', 'Score', 'Cities', 'Projects', 'Ironworks', 'Bauxiteworks', 'Arms Stockpile', 'Emergency Gasoline Reserve', 'Mass Irrigation', 'International Trade Center', 'Missile Launch Pad', 'Nuclear Research Facility', 'Iron Dome', 'Vital Defense System', 'Central Intelligence Agency', 'Center for Civil Engineering', 'Propaganda Bureau', 'Uranium Enrichment Program', 'Urban Planning', 'Advanced Urban Planning', 'Space Program', 'Spy Satellite', 'Moon Landing', 'Pirate Economy', 'Recycling Initiative', 'Telecommunications Satellite', 'Green Technologies', 'Arable Land Agency', 'Clinical Research Center', 'Specialized Police Training Program', 'Advanced Engineering Corps', 'Government Support Agency', 'Research and Development Center', 'Resource Production Center', 'Metropolitan Planning', 'Military Salvage', 'Fallout Shelter', 'Bureau of Domestic Affairs', 'Advanced Pirate Economy', 'Mars Landing', 'Surveillance Network', 'Guiding Satellite', 'Nuclear Launch Facility'])
                        headerwritten = True
                    aaname = nationsjson[0]['alliance']['name']
                    await ctx.send('Getting all nation projects in ' + aaname + ', this might take a little...')
                    tasks = []
                    for nation in nationsjson:
                        if nation['alliance_position'] != 'APPLICANT':
                            totalrows += 1
                            tasks.append(self.projectlisthelper(nation['id'], nations, nation))
                    await asyncio.gather(*tasks)
            if totalrows == 1:
                return
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            credentials = Credentials.from_service_account_file(
                'politics-and-war-302523-9e563382c400.json',
                scopes=scopes
            )
            gc = gspread.authorize(credentials)
            sh = gc.create(aaname + ' Project List Sheet (Scraped ' + str(datetime.now()) + ')')
            sh.share(config.EMAIL, perm_type='anyone', role='writer')
            content = open('projectlist.csv', 'r', encoding='utf-8').read()
            gc.import_csv(sh.id, content)
            worksheet = sh.get_worksheet(0)
            worksheet.resize(rows=totalrows, cols=39)
            worksheet.freeze(rows=1)
            worksheet.sort((4, 'des'))
            worksheet.sort((5, 'des'))
            worksheet.format('1:1', {'textFormat': {'bold': True}})
            rule1 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('G2:AN', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['✔️']),
                    format=CellFormat(backgroundColor=Color(0.715,0.789,0.801))
                )
            )
            rule2 = ConditionalFormatRule(
                ranges=[GridRange.from_a1_range('G2:AN', worksheet)],
                booleanRule=BooleanRule(
                    condition=BooleanCondition('TEXT_EQ', ['❌']),
                    format=CellFormat(backgroundColor=Color(0.953,0.777,0.762))
                )
            )
            rules = get_conditional_format_rules(worksheet)
            rules.append(rule1)
            rules.append(rule2)
            rules.save()
            link = 'https://docs.google.com/spreadsheets/d/%s' % sh.id
            await ctx.send('Finished! Link: ' + link)

    @commands.command()
    async def beigepercentage(self, ctx, aaidlist=None, numdaysstart=None, numdaysend=None, defaaidlist=None):
        if aaidlist is None or numdaysstart is None or numdaysend is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !beigepercentage aaidlist/aalinklist [numdaysstart] [numdaysend] "defaanames"')
        else:
            if int(numdaysstart) < int(numdaysend):
                numdaysstart, numdaysend = numdaysend, numdaysstart
            betweenfirst = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=int(numdaysstart))
            betweenlast = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=int(numdaysend))
            aalist = [await removeaalink(aaid.strip()) for aaid in aaidlist.split(',')]
            defaalist = None if defaaidlist is None else defaaidlist.split(',')
            for aaid in aalist:
                totaloffwars = 0
                totaldefwars = 0
                offwarsbeiged = 0
                defwarsbeiged = 0
                offwarslost = 0
                defwarslost = 0
                wars = []
                aaname = None
                invalidload = False
                for b in ['true', 'false']:
                    pagenum = 1
                    hasMorePages = True
                    args = 'alliance_id: {}, first: 500, page: {}, active: {}, orderBy: {{column: DATE, order: DESC}}'.format(aaid, pagenum, b)
                    while hasMorePages:
                        warsjson, return_val, hasMorePages = await execute_query('wars', args, config.V3_API_KEY)
                        if return_val >= 2:
                            await ctx.send('Page loading failed for alliance ID ' + str(aaid) + ', please try again...')
                            invalidload = True
                            continue
                        elif return_val == 1:
                            await ctx.send('Alliance ID ' + str(aaid) + ' does not exist!')
                            invalidload = True
                            continue
                        elif return_val == 0 and len(warsjson) > 0:
                            if int(warsjson[0]['att_alliance_id']) == int(aaid):
                                aaname = warsjson[0]['attacker']['alliance']['name']
                            elif int(warsjson[0]['def_alliance_id']) == int(aaid):
                                aaname = warsjson[0]['defender']['alliance']['name']
                            for war in warsjson:
                                warstartdate = datetime.strptime(war['date'], '%Y-%m-%dT%H:%M:%S+00:00')
                                isapplicant = war['att_alliance_position'] == 'APPLICANT' if int(war['att_alliance_id']) == int(aaid) else war['def_alliance_position'] == 'APPLICANT'
                                if warstartdate > betweenlast:
                                    continue
                                elif warstartdate < betweenfirst:
                                    hasMorePages = False
                                    break
                                elif not isapplicant:
                                    wars.append(war)
                        if hasMorePages:
                            pagenum += 1
                if invalidload:
                    continue
                elif len(wars) == 0:
                    await ctx.send('No wars found for alliance ' + str(aaid) + ' in this period, or alliance no longer exists.')
                    continue
                for war in wars:
                    if war['attacker'] is None or war['defender'] is None:
                        continue
                    attackerAA = war['attacker']['alliance']['name'] if war['attacker']['alliance'] is not None else 'N/A'
                    defenderAA = war['defender']['alliance']['name'] if war['defender']['alliance'] is not None else 'N/A'
                    if aaname in attackerAA and (defaalist is None or defenderAA in defaalist):
                        totaloffwars += 1
                        if int(war['winner_id']) == int(war['att_id']):
                            offwarsbeiged += 1
                        elif int(war['winner_id']) == int(war['def_id']):
                            offwarslost += 1
                    elif (defaalist is None or attackerAA in defaalist):
                        totaldefwars += 1
                        if int(war['winner_id']) == int(war['att_id']):
                            defwarslost += 1
                        elif int(war['winner_id']) == int(war['def_id']):
                            defwarsbeiged += 1
                pctoffbeiged = 'N/A' if totaloffwars == 0 else round(offwarsbeiged * 100 / totaloffwars)
                pctofflost = 'N/A' if totaloffwars == 0 else round(offwarslost * 100 / totaloffwars)
                pctdefbeiged = 'N/A' if totaldefwars == 0 else round(defwarsbeiged * 100 / totaldefwars)
                pctdeflost = 'N/A' if totaldefwars == 0 else round(defwarslost * 100 / totaldefwars)
                pcttotalwarsbeiged = 'N/A' if totaloffwars + totaldefwars == 0 else round((offwarsbeiged + defwarsbeiged) * 100 / (totaloffwars + totaldefwars))
                pcttotalwarslost = 'N/A' if totaloffwars + totaldefwars == 0 else round((offwarslost + defwarslost) * 100 / (totaloffwars + totaldefwars))
                embed = discord.Embed(color = discord.Color.green())
                embed.set_author(name=aaname + ' Beige Percentages Between ' + str(numdaysend) + ' and ' + str(numdaysstart) + ' Days Ago:')
                embed.add_field(name='Offensive Wars Beiged', value=str(offwarsbeiged) + '/' + str(totaloffwars) + ' (' + str(pctoffbeiged) + '%)', inline=False)
                embed.add_field(name='Offensive Wars Lost', value=str(offwarslost) + '/' + str(totaloffwars) + ' (' + str(pctofflost) + '%)', inline=False)
                embed.add_field(name='Defensive Wars Beiged', value=str(defwarsbeiged) + '/' + str(totaldefwars) + ' (' + str(pctdefbeiged) + '%)', inline=False)
                embed.add_field(name='Defensive Wars Lost', value=str(defwarslost) + '/' + str(totaldefwars) + ' (' + str(pctdeflost) + '%)', inline=False)
                embed.add_field(name='Total Wars Beiged', value=str(offwarsbeiged + defwarsbeiged) + '/' + str(totaloffwars + totaldefwars) + ' (' + str(pcttotalwarsbeiged) + '%)', inline=False)
                embed.add_field(name='Total Wars Lost', value=str(offwarslost + defwarslost) + '/' + str(totaloffwars + totaldefwars) + ' (' + str(pcttotalwarslost) + '%)', inline=False)
                await ctx.send(embed=embed)

def setup(client):
    client.add_cog(Info(client))
