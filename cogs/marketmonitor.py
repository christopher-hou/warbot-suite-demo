import discord
from discord.ext import commands
import aiohttp, re, asyncio, csv, traceback, sqlite3, pnwkit
import sys, os
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from discord.ext.tasks import loop
from datetime import datetime, timedelta, timezone
from pnw_api import execute_query
from helper import *
import config

# Money Coal Oil Uranium Iron Bauxite Lead Gasoline Munitions Steel Aluminum Food
marketvals = [0] * 12
marketvals[0] = 1
highbuy = {'coal': 0, 'oil': 0, 'uranium': 0, 'iron': 0, 'bauxite': 0, 'lead': 0, 'gasoline': 0, 'munitions': 0, 'steel': 0, 'aluminum': 0, 'food': 0, 'credits': 0}
lowsell = {'coal': 0, 'oil': 0, 'uranium': 0, 'iron': 0, 'bauxite': 0, 'lead': 0, 'gasoline': 0, 'munitions': 0, 'steel': 0, 'aluminum': 0, 'food': 0, 'credits': 0}
avgprice = {'coal': 0, 'oil': 0, 'uranium': 0, 'iron': 0, 'bauxite': 0, 'lead': 0, 'gasoline': 0, 'munitions': 0, 'steel': 0, 'aluminum': 0, 'food': 0}
kit = pnwkit.QueryKit(config.V3_API_KEY)
subscription = None
trade_channel = None
bank_monitor_channel = None
one_turn_left_ping = []
already_monitored = []
time_already_monitored = []
one_turn_already_monitored = []
one_turn_time_already_monitored = []
users_list = []
defense_already_monitored = []
defense_time_already_monitored = []
names_registered = []
ids_registered = []
pings_registered = []
trade_already_monitored = []
trade_time_already_monitored = []
low_on_rss = []
out_of_rss = []
not_on_green = []
not_on_green_time = []
almost_gray = []
almost_gray_time = []
bank_already_monitored = []
bank_time_already_monitored = []
registered_low_score = float('inf')
registered_high_score = float('-inf')

class Market(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

    @commands.command()
    async def market(self, ctx):
        rss = ['Money', 'Coal', 'Oil', 'Uranium', 'Iron', 'Bauxite', 'Lead', 'Gasoline', 'Munitions', 'Steel', 'Aluminum', 'Food']
        output = '**Resource Prices:**\n'
        for i in range(len(rss)):
            output += rss[i] + ': $' + '{:,d}'.format(marketvals[i]).strip() + '\n'
        await ctx.send(output)

    @commands.command()
    async def forceupdatemarket(self, ctx, fromcommand=True):
        rss = ['coal', 'oil', 'uranium', 'iron', 'bauxite', 'lead', 'gasoline', 'munitions', 'steel', 'aluminum', 'food', 'credits']
        tradesjson, return_val, _ = await execute_query('top_trade_info', '', config.V3_API_KEY)
        if return_val == 0:
            for trade in tradesjson:
                rs = trade['resource'].replace('credit', 'credits')
                i = rss.index(rs)
                highbuytemp = int(trade['best_buy_offer']['price'])
                lowselltemp = int(trade['best_sell_offer']['price'])
                if highbuytemp != 0 and lowselltemp != 0:
                    if highbuy[rs] != 0 and lowsell[rs] != 0 and (highbuytemp < 1 / 2 * highbuy[rs] or lowselltemp < 1 / 2 * lowsell[rs] or highbuytemp > highbuy[rs] * 2 or lowselltemp > lowsell[rs] * 2):
                        await ctx.send('Abnormal market price for ' + rs + ' detected: usually **$' + str(highbuy[rs]) + '** buy **$' + str(lowsell[rs]) + '** sell, now **$' + str(highbuytemp) + '** buy **$' + str(lowselltemp) + '** sell.')
                        continue
                    highbuy[rs] = highbuytemp
                    lowsell[rs] = lowselltemp
                    if rs != 'credits':
                        marketvals[i + 1] = int((highbuy[rs] + lowsell[rs]) / 2)
                        avgprice[rs] = marketvals[i + 1]
        with open('prices.csv', mode='a', newline='') as csvfile:
            plots = csv.writer(csvfile, delimiter=',')
            plots.writerow([datetime.now(), avgprice['coal'], avgprice['oil'], avgprice['uranium'], avgprice['iron'], avgprice['bauxite'], avgprice['lead'], avgprice['gasoline'], avgprice['munitions'], avgprice['steel'], avgprice['aluminum'], avgprice['food']])
        if fromcommand:
            await ctx.send('Market updated to most recent prices.')

    @commands.command()
    async def pricehistory(self, ctx, rs, numdays):
        rs = rs.lower()
        numdays = int(numdays)
        if numdays <= 0:
            return
        x = []
        y = []
        with open('prices.csv', mode='r', newline='') as csvfile:
            plots = csv.reader(csvfile, delimiter=',')
            index = -1
            for row in plots:
                row = ','.join(row)
                row = row.split(',')
                if 'date' in row:
                    index = row.index(rs)
                    continue
                if index == -1:
                    return
                datemonitored = datetime.strptime(row[0], '%Y-%m-%d %H:%M:%S.%f')
                if datetime.now() - datemonitored <= timedelta(numdays) and int(row[index]) != 0:
                    x.append(datemonitored)
                    y.append(int(row[index]))
        xtemp = []
        ytemp = []
        while x:
            total = 0
            totalnum = 0
            tempdate = x[0]
            for d in x[:]:
                if d.date() == tempdate.date():
                    total += y[0]
                    totalnum += 1
                    x.pop(0)
                    y.pop(0)
                else:
                    xtemp.append(tempdate)
                    ytemp.append(total / totalnum)
                    break
        x = xtemp
        y = ytemp
        plt.plot_date(x, y, xdate=True, linestyle='solid', marker='None')
        plt.xticks(rotation=60)
        ax = plt.gca()
        interval = max(1, (x[-1] - x[0]).days / 6)
        ax.xaxis.set_major_locator(ticker.MultipleLocator(interval))
        plt.title('Average ' + rs.capitalize() + ' Prices')
        plt.tight_layout()
        plt.savefig('graph.png')
        plt.close()
        await ctx.send(file=discord.File('graph.png'))

    @commands.command()
    async def loot(self, ctx, nationid=None):
        nationid = await removelink(nationid)
        if nationid is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !loot [id].')
        elif not nationid.isnumeric():
            await ctx.send('Not a valid nation id.')
        else:
            pagenum = 1
            hasMorePages = True
            defeatnotfound = True
            while hasMorePages:
                args = 'id: {}'.format(nationid)
                nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
                args = 'first: 500, sid: {}, page: {}'.format(nationid, pagenum)
                bankjson, return_val_2, hasMorePages = await execute_query('bankrecs', args, config.V3_API_KEY)
                if return_val >= 2 or return_val_2 >= 2:
                    await ctx.send('Page loading failed, please try again...')
                elif return_val == 1 or return_val_2 == 1:
                    await ctx.send('Nation ID ' + str(nationid) + ' is not a valid nation.')
                elif return_val == 0 and return_val_2 == 0:
                    loserleader = nationsjson[0]['leader_name']
                    losernation = nationsjson[0]['nation_name']
                    loser_warpolicy = nationsjson[0]['war_policy']
                    for transaction in bankjson:
                        if transaction['note'] is not None and 'defeated ' + str(loserleader) + '\'s nation' in transaction['note']:
                            defeatnotfound = False
                            winnerid = transaction['receiver']['id']
                            winnerleader = transaction['receiver']['leader_name']
                            winnernation = transaction['receiver']['nation_name']
                            winner_warpolicy = transaction['receiver']['war_policy']
                            winner_ape = transaction['receiver']['advanced_pirate_economy']
                            datelooted = datetime.strptime(transaction['date'], '%Y-%m-%dT%H:%M:%S+00:00')
                            percentlooted = float(re.search(r'and captured (\d+.\d+)% of their resources', transaction['note']).group(1))
                            loot = [transaction['money'], transaction['coal'], transaction['oil'], transaction['uranium'], transaction['iron'], transaction['bauxite'], transaction['lead'], transaction['gasoline'], transaction['munitions'], transaction['steel'], transaction['aluminum'], transaction['food']]
                            vallooted = round(sum([int(loot[i]) * int(marketvals[i]) for i in range(len(marketvals))]))
                            daysbetween = str((datetime.now() - datelooted).days)
                            if int(daysbetween) >= 90:
                                nationpreholdings = round(vallooted / (percentlooted / 100))
                                nationpostholdings = round(nationpreholdings - vallooted)
                                optimalmult_noape = round(await lootmultiplier('pirate', False, loser_warpolicy, 'raid', True) * 100, 2)
                                optimalmult_ape = round(await lootmultiplier('pirate', True, loser_warpolicy, 'raid', True) * 100, 2)
                                optimalnextloot_noape = round(nationpostholdings * optimalmult_noape / 100)
                                optimalnextloot_ape = round(nationpostholdings * optimalmult_ape / 100)
                                strvallooted = '{:20,.2f}'.format(vallooted).strip()
                                strnationpreholdings = '{:20,.2f}'.format(nationpreholdings).strip()
                                strnationpostholdings = '{:20,.2f}'.format(nationpostholdings).strip()
                                stroptimalnextloot_noape = '{:20,.2f}'.format(optimalnextloot_noape).strip()
                                stroptimalnextloot_ape = '{:20,.2f}'.format(optimalnextloot_ape).strip()
                                nationlootstring0 = '⚠️WARNING: A winning war was found in the bank logs, but this was from ' + str(daysbetween) + ' days ago, and is likely not to be accurate.⚠️\n'
                                nationlootstring1 = '__' + loserleader + ' of ' + losernation + '__: Last beiged on ' + str(datelooted) + ' by ' + winnerleader + ' of ' + winnernation + ' (' + daysbetween + ' days ago)\n'
                                nationlootstring2 = 'Beige value: $' + str(strvallooted) + ' // ' + str(percentlooted) + '% holdings looted\n'
                                nationlootstring3 = 'Pre-loot net holdings: $' + str(strnationpreholdings) + ' // Post-loot net holdings: $' + str(strnationpostholdings) + '\n'
                                nationlootstring4 = 'Max lootable on pirate/raid: **$' + str(stroptimalnextloot_noape) + '** (' + str(optimalmult_noape) + '%) without APE // **$' + str(stroptimalnextloot_ape) + '** (' + str(optimalmult_ape) + '%) with APE'
                                await ctx.send('=======\n' + nationlootstring0 + nationlootstring1 + nationlootstring2 + nationlootstring3 + nationlootstring4 + '\n=======')
                                return
                            args = 'or_id: {0}, first: 1000, active: false'.format(nationid)
                            warsjson, _, _ = await execute_query('wars', args, config.V3_API_KEY)
                            warfound = False
                            noallianceloot = True
                            mult = None
                            alliancepercentlooted = None
                            allianceloot = None
                            allliancevallooted = None
                            for war in warsjson:
                                wartype = war['war_type']
                                if int(war['att_id']) == int(nationid) and int(war['def_id']) == int(winnerid):
                                    attackeriswinner = False
                                    mult = await lootmultiplier(winner_warpolicy, winner_ape, loser_warpolicy, wartype, attackeriswinner)
                                    for attack in war['attacks']:
                                        if attack['type'].lower() == 'victory' and int(attack['att_id']) == int(winnerid):
                                            warfound = True
                                            break
                                    if not warfound:
                                        continue
                                    for attack in war['attacks']:
                                        if attack['type'].lower() == 'allianceloot' and int(attack['att_id']) == int(winnerid):
                                            noallianceloot = False
                                            alliancepercentlooted = float(re.search(r'looted (\d+.\d+)% of', attack['loot_info']).group(1))
                                            allianceloot = [attack['money_looted'], attack['coal_looted'], attack['oil_looted'], attack['uranium_looted'], attack['iron_looted'], attack['bauxite_looted'], attack['lead_looted'], attack['gasoline_looted'], attack['munitions_looted'], attack['steel_looted'], attack['aluminum_looted'], attack['food_looted']]
                                            allliancevallooted = round(sum([int(allianceloot[i]) * int(marketvals[i]) for i in range(len(marketvals))]))
                                            break
                                elif int(war['def_id']) == int(nationid) and int(war['att_id']) == int(winnerid):
                                    attackeriswinner = True
                                    mult = await lootmultiplier(winner_warpolicy, winner_ape, loser_warpolicy, wartype, attackeriswinner)
                                    for attack in war['attacks']:
                                        if attack['type'].lower() == 'victory' and int(attack['att_id']) == int(winnerid):
                                            warfound = True
                                            break
                                    if not warfound:
                                        continue
                                    for attack in war['attacks']:
                                        if attack['type'].lower() == 'allianceloot' and int(attack['att_id']) == int(winnerid):
                                            noallianceloot = False
                                            alliancepercentlooted = float(re.search(r'looted (\d+.\d+)% of', attack['loot_info']).group(1))
                                            allianceloot = [attack['money_looted'], attack['coal_looted'], attack['oil_looted'], attack['uranium_looted'], attack['iron_looted'], attack['bauxite_looted'], attack['lead_looted'], attack['gasoline_looted'], attack['munitions_looted'], attack['steel_looted'], attack['aluminum_looted'], attack['food_looted']]
                                            allliancevallooted = round(sum([int(allianceloot[i]) * int(marketvals[i]) for i in range(len(marketvals))]))
                                            break
                                if warfound:
                                    break
                            if not warfound:
                                await ctx.send('For some reason, a winning war was found in the bank logs, but not in the war logs.\nLooted by ID ' + str(winnerid) + ' on ' + str(datelooted))
                            else:
                                daysbetween = str((datetime.now() - datelooted).days)
                                nationpreholdings = round(vallooted / (percentlooted / 100))
                                nationpostholdings = round(nationpreholdings - vallooted)
                                optimalmult_noape = round(await lootmultiplier('pirate', False, loser_warpolicy, 'raid', True) * 100, 2)
                                optimalmult_ape = round(await lootmultiplier('pirate', True, loser_warpolicy, 'raid', True) * 100, 2)
                                optimalnextloot_noape = round(nationpostholdings * optimalmult_noape / 100)
                                optimalnextloot_ape = round(nationpostholdings * optimalmult_ape / 100)
                                strvallooted = '{:20,.2f}'.format(vallooted).strip()
                                strnationpreholdings = '{:20,.2f}'.format(nationpreholdings).strip()
                                strnationpostholdings = '{:20,.2f}'.format(nationpostholdings).strip()
                                stroptimalnextloot_noape = '{:20,.2f}'.format(optimalnextloot_noape).strip()
                                stroptimalnextloot_ape = '{:20,.2f}'.format(optimalnextloot_ape).strip()
                                nationlootstring0 = '__' + loserleader + ' of ' + losernation + '__: Last beiged on ' + str(datelooted) + ' by ' + winnerleader + ' of ' + winnernation + ' (' + daysbetween + ' days ago)\n'
                                nationlootstring1 = 'Beige value: $' + str(strvallooted) + ' // ' + str(percentlooted) + '% holdings looted\n'
                                nationlootstring2 = 'Pre-loot net holdings: $' + str(strnationpreholdings) + ' // Post-loot net holdings: $' + str(strnationpostholdings) + '\n'
                                nationlootstring3 = 'Max lootable on pirate/raid: **$' + str(stroptimalnextloot_noape) + '** (' + str(optimalmult_noape) + '%) without APE // **$' + str(stroptimalnextloot_ape) + '** (' + str(optimalmult_ape) + '%) with APE\n'
                                if noallianceloot:
                                    banklootstring = 'No alliance bank loot info was found, meaning this nation either was allianceless or an applicant at the time of beige.'
                                else:
                                    alliancepreholdings = round(allliancevallooted / (alliancepercentlooted / 100)) if alliancepercentlooted != 0 else 0
                                    alliancepostholdings = max(0, round(alliancepreholdings - allliancevallooted))
                                    strallliancevallooted = '{:20,.2f}'.format(allliancevallooted).strip()
                                    stralliancepreholdings = '{:20,.2f}'.format(alliancepreholdings).strip()
                                    stralliancepostholdings = '{:20,.2f}'.format(alliancepostholdings).strip()
                                    banklootstring = 'Alliance beige value: **$' + str(strallliancevallooted) + '** (' + str(alliancepercentlooted) + '%) // $' + str(stralliancepreholdings) + ' total value before // $' + str(stralliancepostholdings) + ' total value after'
                                await ctx.send('=======\n' + nationlootstring0 + nationlootstring1 + nationlootstring2 + nationlootstring3 + banklootstring + '\n=======')
                                return
                    if hasMorePages:
                        pagenum += 1
            if defeatnotfound:
                await ctx.send('No recent defeats found.')

    @commands.command()
    async def myloot(self, ctx, *args):
        if len(args) == 0:
            await ctx.send('Not enough arguments. Make sure you\'re doing !myloot copyloot')
        else:
            try:
                arg = args[0]
                for word in args[1:]:
                    arg = arg + ' ' + word
                arg = arg.strip().replace('$', '').replace(',', '').replace('  ', ' ').split(' ')[1:]
                arg.insert(0, arg.pop())
                arg[4], arg[5] = arg[5], arg[4]
                arg[5], arg[6] = arg[6], arg[5]
                totalval = round(sum([float(arg[i]) * int(marketvals[i]) for i in range(len(marketvals))]))
                vallooted = round(totalval * 0.14)
                await ctx.send('Your current resources are valued at **$' + '{:20,.2f}'.format(totalval).strip() + '**. Assuming raid/pirate, this beige would be worth **$' + '{:20,.2f}'.format(vallooted).strip() + '**.')
            except Exception as e:
                await ctx.send('Not a correct input, make sure you\'re copying the whole line!')

    @commands.command()
    async def spyopval(self, ctx, *args):
        if len(args) == 0:
            await ctx.send('Not enough arguments. Make sure you\'re doing !spyopval copyspyop')
        else:
            try:
                arg = args[0]
                for word in args[1:]:
                    arg = arg + ' ' + word
                arg = arg.replace('\r\n', '').replace(',', '')
                vallooted = 0
                notfound = []
                for i, rss in enumerate(['money', 'coal', 'oil', 'uranium', 'iron', 'bauxite', 'lead', 'gasoline', 'munitions', 'steel', 'aluminum', 'food']):
                    r = None
                    if rss == 'money':
                        r = re.search(r' \$(\d+.\d+)', arg)
                    else:
                        r = re.search(rf' (\d+.\d+) {rss}', arg)
                    if r is None:
                        notfound.append(rss)
                    else:
                        vallooted += float(r.group(1).strip()) * int(marketvals[i])
                vallooted = round(vallooted * 0.14)
                missingrss = ', '.join(notfound)
                if missingrss == '':
                    missingrss = 'None'
                await ctx.send('Zeroed resources: ' + missingrss)
                await ctx.send('Assuming raid/pirate, this beige would be worth **$' + '{:20,.2f}'.format(vallooted).strip() + '**.')
            except Exception as e:
                print(e)
                await ctx.send('Not a correct input, make sure you\'re copying the whole op please!')

    @commands.command()
    async def lootval(self, ctx, *args):
        if len(args) == 0:
            await ctx.send('Not enough arguments. Make sure you\'re doing !lootval [copylootmessage]')
        else:
            try:
                arg = args[0]
                for word in args[1:]:
                    arg = arg + ' ' + word
                arg = arg.replace('\r\n', '').replace(',', '').lower()
                vallooted = 0
                notfound = []
                for i, rss in enumerate(['money', 'coal', 'oil', 'uranium', 'iron', 'bauxite', 'lead', 'gasoline', 'munitions', 'steel', 'aluminum', 'food']):
                    r = None
                    if rss == 'money':
                        r = re.search(r' \$(\d+(\.\d+)?)', arg)
                    else:
                        r = re.search(rf' (\d+(\.\d+)?) {rss}', arg)
                    if r is None or float(r.group(1).strip()) == 0:
                        notfound.append(rss)
                    else:
                        vallooted += float(r.group(1).strip()) * int(marketvals[i])
                vallooted = round(vallooted)
                missingrss = ', '.join(notfound)
                if missingrss == '':
                    missingrss = 'None'
                await ctx.send('Zeroed resources: ' + missingrss)
                await ctx.send('This beige was worth **$' + '{:20,.2f}'.format(vallooted).strip() + '**.')
            except Exception as e:
                await ctx.send('Not a correct input, make sure you\'re copying the whole loot message please!')

    @commands.command()
    async def banklootval(self, ctx, *args):
        if len(args) == 0:
            await ctx.send('Not enough arguments. Make sure you\'re doing !banklootval [copylootmessage]')
        else:
            try:
                arg = args[0]
                for word in args[1:]:
                    arg = arg + ' ' + word
                arg = arg.replace('\r\n', '').replace(',', '')
                r = re.search(r'looted (\d+.\d+)% of .*\'s alliance bank taking: \$(\d+) (\d+) Coal (\d+) Oil (\d+) Uranium (\d+) Iron (\d+) Bauxite (\d+) Lead (\d+) Gasoline (\d+) Munitions (\d+) Steel (\d+) Aluminum and (\d+) Food', arg)
                percentlooted = float(r.group(1).strip())
                loot = [r.group(2).strip(), r.group(3).strip(), r.group(4).strip(), r.group(5).strip(), r.group(6).strip(), r.group(7).strip(), r.group(8).strip(), r.group(9).strip(), r.group(10).strip(), r.group(11).strip(), r.group(12).strip(), r.group(13).strip()]
                vallooted = round(sum([float(loot[i]) * int(marketvals[i]) for i in range(len(marketvals))]))
                bankval = round(vallooted / (percentlooted / 100))
                await ctx.send('This beige was worth **$' + '{:20,.2f}'.format(vallooted).strip() + '**. ' + str(percentlooted) + '% of the bank was looted, putting the total estimated bank value at **$' + '{:20,.2f}'.format(bankval).strip() + '**.')
            except Exception as e:
                await ctx.send('Not a correct input, make sure you\'re copying the whole bank loot message please!')

    @commands.command()
    async def lootlist(self, ctx, waridlist):
        waridlist = [int(id) for id in waridlist.split(',')]
        if len(waridlist) == 0:
            await ctx.send('Not enough arguments. Make sure you\'re doing !lootlist [waridlist]')
        totallooted = 0
        args = 'id: {}, active: false'.format(waridlist)
        warsjson, return_val, _ = await execute_query('wars', args, config.V3_API_KEY)
        if return_val == 0:
            for war in warsjson:
                nationloot = ''
                allianceloot = ''
                for attack in war['attacks']:
                    if attack['loot_info'] is not None:
                        loot_message = attack['loot_info'].replace('\r\n', '').replace(',', '').replace('$', '')
                        if ' and looted ' in loot_message:
                            nationloot = loot_message
                        elif '\'s alliance bank taking' in loot_message:
                            allianceloot = loot_message
                r = re.search(r'and looted (.*?) (.*?) Coal (.*?) Oil (.*?) Uranium (.*?) Iron (.*?) Bauxite (.*?) Lead (.*?) Gasoline (.*?) Munitions (.*?) Steel (.*?) Aluminum and (.*?) Food', nationloot)
                loot = [r.group(1).strip(), r.group(2).strip(), r.group(3).strip(), r.group(4).strip(), r.group(5).strip(), r.group(6).strip(), r.group(7).strip(), r.group(8).strip(), r.group(9).strip(), r.group(10).strip(), r.group(11).strip(), r.group(12).strip()]
                vallooted = round(sum([int(loot[i]) * int(marketvals[i]) for i in range(len(marketvals))]))
                r = re.search(r'taking: (.*?) (.*?) Coal (.*?) Oil (.*?) Uranium (.*?) Iron (.*?) Bauxite (.*?) Lead (.*?) Gasoline (.*?) Munitions (.*?) Steel (.*?) Aluminum and (.*?) Food', str(allianceloot))
                vallooted2 = 0
                if r != None:
                    loot = [r.group(1).strip(), r.group(2).strip(), r.group(3).strip(), r.group(4).strip(), r.group(5).strip(), r.group(6).strip(), r.group(7).strip(), r.group(8).strip(), r.group(9).strip(), r.group(10).strip(), r.group(11).strip(), r.group(12).strip()]
                    vallooted2 = round(sum([int(loot[i]) * int(marketvals[i]) for i in range(len(marketvals))]))
                totallooted += vallooted + vallooted2
                await ctx.send('War ID ' + str(war['id']) + ': Nation loot $' + '{:20,.2f}'.format(vallooted).strip() + ', bank loot $' + '{:20,.2f}'.format(vallooted2).strip())
        await ctx.send('Total looted between all wars: $' + '{:20,.2f}'.format(totallooted).strip())

    @commands.command()
    async def tradesnipeleaderboard(self, ctx, days):
        leaderboard = ''
        con = sqlite3.Connection('tradehistory.db')
        sql = 'SELECT nationid, nationname, SUM(minprofit) AS totalprofit, COUNT(minprofit) AS tradecount, MAX(tradedate) FROM tradehistory WHERE JULIANDAY(\'NOW\') - JULIANDAY(tradedate) < ' + str(days) + ' GROUP BY nationid ORDER BY totalprofit DESC LIMIT 20'
        nationranking = list(con.execute(sql))
        con.close()
        for i, nation in enumerate(nationranking):
            leaderboard += str(i + 1) + '. ' + nation[1] + ': ' + "${:,.2f}".format(nation[2]) + ' (' + str(nation[3]) + ' total trades)\n'
        embed = discord.Embed(
            title='Trade Snipe ' + str(days) + '-Day Leaderboard:',
            description = leaderboard.strip(),
            color = discord.Color.green())
        await ctx.send(embed=embed)

class Monitor(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_ready(self):
        global subscription, trade_channel, bank_monitor_channel
        subscription = await kit.subscribe("trade", "create")
        trade_channel = self.client.get_channel(config.trade_alert_channel_id)
        bank_monitor_channel = self.client.get_channel(config.alliance_bank_monitor_channel_id)
        testmode = False
        self.marketprices.start()
        if not testmode:
            self.remindme_check.start()
            self.beigemonitorrun.start()
            #self.monitor.start()
            self.users_update.start()
            self.defensemonitor.start()
            self.trademonitor.start()
            self.check_no_captcha.start()
            self.trademonitorclean.start()
            self.automaticwarchannelupdate.start()
            self.warmonitor.start()
            self.rsscolormonitor.start()
            self.bankmonitor.start()

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

    @loop(seconds=30)
    async def remindme_check(self):
        await self.client.wait_until_ready()
        towrite = []
        with open('remindme.csv', mode='r', newline='') as csvfile:
            reader = csv.reader(csvfile, delimiter=',')
            for row in reader:
                if len(row) > 0:
                    timeset = datetime.strptime(row[2], '%Y-%m-%d %H:%M:%S.%f')
                    try:
                        if datetime.now() - timeset >= timedelta(seconds=int(row[3])):
                            reminder_alert_channel = self.client.get_channel(int(row[4]))
                            await reminder_alert_channel.send(row[0] + ', your scheduled reminder: ' + row[1])
                            if len(row) > 5 and int(row[5]) > 0:
                                timeset_new = datetime.now()
                                towrite.append([row[0], row[1], timeset_new, row[5], row[4], row[5]])
                        else:
                            towrite.append(row)
                    except Exception as e:
                        exc_type, exc_obj, exc_tb = sys.exc_info()
                        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                        print(exc_type, fname, exc_tb.tb_lineno)
        with open('remindme.csv', mode='w', newline='') as csvfile:
            transactions = csv.writer(csvfile, delimiter=',')
            for row in towrite:
                transactions.writerow(row)

    @loop(seconds=15)
    async def beigemonitorrun(self):
        await self.client.wait_until_ready()
        alert_channel = self.client.get_channel(config.alert_channel_id)
        try:
            file = open('beigemonitor.txt', 'r')
            lines = file.readlines()
            ids_to_delete = []
            for line in lines:
                info_arr = line.split('\t')
                nationid = info_arr[0].strip()
                requester = info_arr[1].strip()
                nation_name = info_arr[3].strip()

                args = 'id: {}'.format(nationid)
                nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
                if return_val == 0:
                    nationjson = nationsjson[0]
                    color = nationjson['color']
                    score = nationjson['score']
                    cities = str(nationjson['num_cities'])
                    infra = 0
                    for city in nationjson['cities']:
                        infra += city['infrastructure']
                    infrapercity = str(round(float(infra) / int(cities)))
                    soldiers = str(nationjson['soldiers'])
                    tanks = str(nationjson['tanks'])
                    planes = str(nationjson['aircraft'])
                    ships = str(nationjson['ships'])
                    name = nationjson['leader_name']
                    alliance = nationjson['alliance']['name'] if nationjson['alliance'] is not None else 'None'
                    beigeturns = nationjson['beige_turns']
                    if color != 'beige':
                        ids_to_delete.append(nationid)
                        embed = discord.Embed(
                            title = nation_name,
                            description = '[' + name + ']' + '(https://politicsandwar.com/nation/war/declare/id=' + nationid + ') | ' + alliance,
                            color = discord.Color.green())
                        val1 = str(score) + ' ns | ' + cities + ' cities | ' + infrapercity + ' infra avg'
                        val2 = soldiers + ' <:pnwsoldier:778890355483082762> | '  + tanks + ' <:pnwtank:778890355785072650> | ' + planes + ' <:pnwplane:778890355457654814> | ' + ships + ' <:pnwship:778890355545735198>'
                        embed.add_field(name='Information', value=val1+'\n\n'+val2, inline=False)
                        if [requester, nation_name] in one_turn_left_ping:
                            one_turn_left_ping.remove([requester, nation_name])
                        await alert_channel.send(requester + ', ' + nation_name + ' is out of beige!')
                        await alert_channel.send(embed=embed)
                    else:
                        if int(beigeturns) == 1 and [requester, nation_name] not in one_turn_left_ping:
                            one_turn_left_ping.append([requester, nation_name])
                            await alert_channel.send(requester + ', there is one more turn before ' + nation_name + ' leaves beige!')
            file = open('beigemonitor.txt', 'r')
            lines = file.readlines()
            file = open('beigemonitor.txt', 'w')
            for line in lines:
                deleteline = False
                for id_to_delete in ids_to_delete:
                    if id_to_delete in line.strip('\n'):
                        deleteline = True
                if not deleteline:
                    file.write(line)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
            await print_and_format_error(self.client, traceback.format_exc())
            pass

    @loop(seconds=20)
    async def monitor(self):
        await self.client.wait_until_ready()
        global users_list, already_monitored, time_already_monitored, one_turn_already_monitored, one_turn_time_already_monitored
        war_alert_channel = self.client.get_channel(config.war_alert_channel_id)
        amfile = open('alreadymonitored.txt', 'r')
        already_monitored = amfile.read().split('\n')
        if already_monitored == ['']:
            already_monitored = []
        tamfile = open('timealreadymonitored.txt', 'r')
        time_already_monitored = [x for x in tamfile.read().split('\n') if x]
        if time_already_monitored == ['']:
            time_already_monitored = []
        time_already_monitored = [datetime.strptime(time, '%Y-%m-%d %H:%M:%S.%f') for time in time_already_monitored]
        if not users_list:
            return
        try:
            while len(time_already_monitored) > 0 and datetime.now() - time_already_monitored[0] > timedelta(10):
                already_monitored.pop(0)
                time_already_monitored.pop(0)
            while len(one_turn_already_monitored) > 0 and datetime.now() - one_turn_time_already_monitored[0] > timedelta(1):
                one_turn_already_monitored.pop(0)
                one_turn_time_already_monitored.pop(0)
            pagenum = 1
            hasMorePages = True
            while hasMorePages:
                args = 'first: 500, page: {}, alliance_id: {}, vmode: false'.format(pagenum, config.monitor_alliance_ids)
                nationsjson, return_val, hasMorePages = await execute_query('nations', args, config.V3_API_KEY)
                if return_val == 0:
                    for nation in nationsjson:
                        mentions = ''
                        if ((nation['color'] != 'beige' and nation['nation_name'] not in already_monitored) or (nation['beige_turns'] == 1 and nation['nation_name'] not in one_turn_already_monitored)) and nation['defensive_wars_count'] != 3:
                            nationid = nation['id']
                            score = float(nation['score'])
                            cities = str(nation['num_cities'])
                            totalinfra = 0
                            for city in nation['cities']:
                                totalinfra += city['infrastructure']
                            avginfra = round(float(totalinfra) / int(cities))
                            defensivewars = nation['defensive_wars_count']
                            soldiers = str(nation['soldiers'])
                            tanks = str(nation['tanks'])
                            planes = str(nation['aircraft'])
                            ships = str(nation['ships'])
                            nationname = nation['nation_name']
                            name = nation['leader_name']
                            alliance = nation['alliance']['name']
                            beige = str(nation['beige_turns'])
                            if nation['beige_turns'] == 1:
                                if score >= registered_low_score * 3/4 and score <= registered_high_score * 5/2:
                                    embed = discord.Embed(
                                        title = nationname,
                                        description = '[' + name + ']' + '(https://politicsandwar.com/nation/war/declare/id=' + str(nationid) + ') | ' + alliance,
                                        color = discord.Color.green())
                                    val1 = str(score) + ' ns | ' + cities + ' cities | ' + str(avginfra) + ' infra avg | ' + beige + ' beige turns | ' + str(3 - defensivewars) + ' open slots'
                                    val2 = soldiers + ' <:pnwsoldier:778890355483082762> | '  + tanks + ' <:pnwtank:778890355785072650> | ' + planes + ' <:pnwplane:778890355457654814> | ' + ships + ' <:pnwship:778890355545735198>'
                                    embed.add_field(name='Information', value=val1+'\n\n'+val2, inline=False)
                                    await war_alert_channel.send('Leaving beige in 1 turn: ' + nationname + ' at score ' + str(score))
                                    await war_alert_channel.send(embed=embed)
                                one_turn_already_monitored.append(nationname)
                                one_turn_time_already_monitored.append(datetime.now())
                            elif nation['color'] != 'beige':
                                for user in users_list:
                                    user_score = user[0]
                                    mention_id = user[1]
                                    offwars = user[2]
                                    mintanks = user[3]
                                    minplanes = user[4]
                                    minships = user[5]
                                    mininfra = user[6]
                                    user_cities = user[7]
                                    if score >= user_score * 3/4 and score <= user_score * 5/2 and int(cities) - int(user_cities) < 50 and defensivewars != 3 and offwars > 0 and (int(tanks) >= mintanks or int(planes) >= minplanes or int(ships) >= minships or avginfra >= mininfra):
                                        mentions += mention_id + ' '
                                if len(mentions) > 0:
                                    embed = discord.Embed(
                                        title = nationname,
                                        description = '[' + name + ']' + '(https://politicsandwar.com/nation/war/declare/id=' + str(nationid) + ') | ' + alliance,
                                        color = discord.Color.green())
                                    val1 = str(score) + ' ns | ' + cities + ' cities | ' + str(avginfra) + ' infra avg | ' + beige + ' beige turns | ' + str(3 - defensivewars) + ' open slots'
                                    val2 = soldiers + ' <:pnwsoldier:778890355483082762> | '  + tanks + ' <:pnwtank:778890355785072650> | ' + planes + ' <:pnwplane:778890355457654814> | ' + ships + ' <:pnwship:778890355545735198>'
                                    embed.add_field(name='Information', value=val1+'\n\n'+val2, inline=False)
                                    await war_alert_channel.send(nationname + ' at score ' + str(score) + ' is out of beige! ' + mentions)
                                    await war_alert_channel.send(embed=embed)
                                    market = self.client.get_cog('Market')
                                    await market.loot(war_alert_channel, str(nationid))
                                already_monitored.append(nationname)
                                time_already_monitored.append(datetime.now())
                        elif (nation['defensive_wars_count'] == 3 or nation['color'] == 'beige') and nation['nation_name'] in already_monitored:
                            index = already_monitored.index(nation['nation_name'])
                            del already_monitored[index]
                            del time_already_monitored[index]
                    if hasMorePages:
                        pagenum += 1
            with open('alreadymonitored.txt', 'w') as amfile:
                amfile.write('\n'.join(already_monitored))
            with open('timealreadymonitored.txt', 'w') as tamfile:
                for time in time_already_monitored:
                    tamfile.write(time.strftime('%Y-%m-%d %H:%M:%S.%f' + '\n'))
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
            await print_and_format_error(self.client, traceback.format_exc())
            pass

    @loop(seconds=180)
    async def users_update(self):
        try:
            global users_list, names_registered, ids_registered, pings_registered, registered_low_score, registered_high_score
            await self.client.wait_until_ready()
            write_lines = []
            registered_low_score = float('inf')
            registered_high_score = float('-inf')
            with open('users.csv', mode='r', newline='') as csvfile:
                for line in csv.reader(csvfile, delimiter=','):
                    if len(line) == 0:
                        continue
                    write_lines.append(line)
            for i in range(len(write_lines)):
                async with aiohttp.ClientSession() as session:
                    args = 'id: {}'.format(write_lines[i][0])
                    nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
                    if return_val == 0:
                        nationjson = nationsjson[0]
                        user_score_new = str(nationjson['score'])
                        registered_low_score = min(float(user_score_new), registered_low_score)
                        registered_high_score = max(float(user_score_new), registered_high_score)
                        wars_new = 0
                        for war in nationjson['wars']:
                            if write_lines[i][0] == str(war['att_id']):
                                wars_new += 1
                        cities_new = str(nationjson['num_cities'])
                        pirateeconomy = 1 if nationjson['pirate_economy'] else 0
                        advancedpirateeconomy = 1 if nationjson['advanced_pirate_economy'] else 0
                        warsremaining = str(5 + int(pirateeconomy) + int(advancedpirateeconomy) - int(wars_new))
                        write_lines[i][2] = user_score_new
                        write_lines[i][4] = warsremaining
                        write_lines[i][9] = cities_new
            with open('users.csv', mode='w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerows(write_lines)
            users_list = []
            names_registered = []
            ids_registered = []
            pings_registered = []
            with open('users.csv', mode='r', newline='') as csvfile:
                for line in csv.reader(csvfile, delimiter=','):
                    if len(line) == 0:
                        continue
                    users_list.append([float(line[2]), line[1], int(line[4]), int(line[5]), int(line[6]), int(line[7]), float(line[8]), int(line[9])])
                    names_registered.append(line[3])
                    ids_registered.append(int(line[0]))
                    pings_registered.append(line[1])
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
            await print_and_format_error(self.client, traceback.format_exc())
            pass

    @loop(seconds=15)
    async def defensemonitor(self):
        await self.client.wait_until_ready()
        alert_channel = self.client.get_channel(config.alert_channel_id)
        private_alert_channel = self.client.get_channel(config.private_alert_channel_id)
        alliance_alert_channel = self.client.get_channel(config.alliance_alert_channel_id)
        try:
            while len(defense_time_already_monitored) > 0 and datetime.now() - defense_time_already_monitored[0] > timedelta(1):
                defense_already_monitored.pop(0)
                defense_time_already_monitored.pop(0)
            warsjson, return_val, _ = await execute_query('wars', 'first: 20, orderBy: {column: DATE, order: DESC}', config.V3_API_KEY)
            if return_val == 0:
                for war in warsjson:
                    nation = war['attacker']['nation_name']
                    nationid_def = int(war['defender']['id'])
                    nationid = int(war['attacker']['id'])
                    offspies = str(war['attacker']['spies'])
                    if (nation, nationid_def) not in defense_already_monitored and (nationid_def in ids_registered or nationid_def in config.ids_ob):
                        defense_already_monitored.append((nation, nationid_def))
                        defense_time_already_monitored.append(datetime.now())
                        args = 'id: {}'.format(nationid)
                        userjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
                        if return_val == 0:
                            userjson = userjson[0]
                            score = float(userjson['score'])
                            nationname = userjson['nation_name']
                            name = userjson['leader_name']
                            alliance = userjson['alliance']['name'] if userjson['alliance'] is not None else 'None'
                            cities = str(userjson['num_cities'])
                            infra = 0
                            for city in userjson['cities']:
                                infra += city['infrastructure']
                            infrapercity = str(round(float(infra) / int(cities)))
                            soldiers = str(userjson['soldiers'])
                            tanks = str(userjson['tanks'])
                            planes = str(userjson['aircraft'])
                            ships = str(userjson['ships'])
                            embed = discord.Embed(
                                title = nationname,
                                description = '[' + name + ']' + '(https://politicsandwar.com/nation/id=' + str(nationid) + ') | ' + alliance,
                                color = discord.Color.green())
                            val1 = str(score) + ' ns | ' + cities + ' cities | ' + infrapercity + ' infra avg'
                            val2 = soldiers + ' <:pnwsoldier:778890355483082762> | '  + tanks + ' <:pnwtank:778890355785072650> | ' + planes + ' <:pnwplane:778890355457654814> | ' + ships + ' <:pnwship:778890355545735198> | ' + offspies + ' <:pnwspy:1156821759010545725>'
                            embed.add_field(name='Information', value=val1+'\n\n'+val2, inline=False)
                            if nationid_def in ids_registered:
                                hitname = names_registered[ids_registered.index(nationid_def)]
                                mention = pings_registered[ids_registered.index(nationid_def)]
                                await alert_channel.send(mention + ' ' + hitname + ', your nation is under attack by ' + nationname + ' at score ' + str(score) + '!')
                                await alert_channel.send(embed=embed)
                            if nationid_def in config.ids_ob:
                                hitname = config.names_ob[config.ids_ob.index(nationid_def)]
                                mention = config.pings_ob[config.ids_ob.index(nationid_def)] + ' '
                                if mention == '<@225823086904082432>' or mention == '<@328080116880244737>':
                                    mention = ''
                                await private_alert_channel.send('<@225823086904082432> ' + hitname + ' is getting hit by ' + nationname + ' at score ' + str(score))
                                await private_alert_channel.send(embed=embed)
                                await alliance_alert_channel.send(mention + '<@225823086904082432> <@328080116880244737> ' + hitname + ' is getting hit by ' + nationname + ' at score ' + str(score))
                                await alliance_alert_channel.send(embed=embed)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
            await print_and_format_error(self.client, traceback.format_exc())
            pass

    @loop(seconds=1800)
    async def marketprices(self):
        await self.client.wait_until_ready()
        try:
            rss = ['coal', 'oil', 'uranium', 'iron', 'bauxite', 'lead', 'gasoline', 'munitions', 'steel', 'aluminum', 'food', 'credits']
            tradesjson, return_val, _ = await execute_query('top_trade_info', '', config.V3_API_KEY)
            if return_val == 0:
                for trade in tradesjson:
                    rs = trade['resource'].replace('credit', 'credits')
                    i = rss.index(rs)
                    highbuytemp = int(trade['best_buy_offer']['price'])
                    lowselltemp = int(trade['best_sell_offer']['price'])
                    if highbuytemp != 0 and lowselltemp != 0:
                        if highbuy[rs] != 0 and lowsell[rs] != 0 and (highbuytemp < 1 / 2 * highbuy[rs] or lowselltemp < 1 / 2 * lowsell[rs] or highbuytemp > highbuy[rs] * 2 or lowselltemp > lowsell[rs] * 2):
                            continue
                        highbuy[rs] = highbuytemp
                        lowsell[rs] = lowselltemp
                        if rs != 'credits':
                            marketvals[i + 1] = int((highbuy[rs] + lowsell[rs]) / 2)
                            avgprice[rs] = marketvals[i + 1]
            with open('prices.csv', mode='a', newline='') as csvfile:
                plots = csv.writer(csvfile, delimiter=',')
                plots.writerow([datetime.now(), avgprice['coal'], avgprice['oil'], avgprice['uranium'], avgprice['iron'], avgprice['bauxite'], avgprice['lead'], avgprice['gasoline'], avgprice['munitions'], avgprice['steel'], avgprice['aluminum'], avgprice['food']])
                csvfile.close()
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
            await print_and_format_error(self.client, traceback.format_exc())
            pass

    async def traderesult(self, rs, offertype, quant, nationid, ppu, otherppu):
        accepted = False
        acceptedbynations = []
        already_added = []
        offernation = 'None'
        offeralliance = 'None'
        embed = discord.Embed(color = discord.Color.green())
        await asyncio.sleep(60)
        args = 'id: {}'.format(nationid)
        nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
        tradesjson, return_val2, _ = await execute_query('trades', '', config.V3_API_KEY)
        if return_val == 0 and return_val2 == 0:
            offernation = nationsjson[0]['nation_name']
            offeralliance = nationsjson[0]['alliance']['name'] if nationsjson[0]['alliance'] is not None else 'None'
            for trade in tradesjson:
                if int(trade['sender_id']) == int(nationid):
                    if trade['offer_resource'] == rs and trade['buy_or_sell'] == offertype and int(trade['price']) == int(ppu):
                        nationname = trade['receiver']['nation_name']
                        alliance = trade['receiver']['alliance']['name'] if trade['receiver']['alliance'] is not None else 'None'
                        acceptedbynations.append([trade['receiver_id'], nationname])
                        accepted = True
                        if nationname not in already_added:
                            already_added.append(nationname)
                            embed.set_author(name=offertype.capitalize() + ' ' + str(quant) + ' ' + rs + ' at $' + str(ppu))
                            embed.add_field(name='Trade accepted by: ' + nationname + ' of ' + alliance, value='https://politicsandwar.com/nation/id=' + str(trade['receiver_id']), inline=False)
            if accepted == False:
                embed.set_author(name=offertype.capitalize() + ' ' + str(quant) + ' ' + rs + ' at $' + str(ppu))
                embed.add_field(name='N/A', value='This trade was likely self-withdrawn.', inline=False)
            embed.add_field(name='Trade offered by: ' + offernation + ' of ' + offeralliance, value='https://politicsandwar.com/nation/id=' + str(nationid), inline=False)
            minprofit = '$' + str(abs((int(ppu) - int(otherppu)) * int(quant)))
            minprofitdisplay = '${:,.0f}'.format(abs((int(ppu) - int(otherppu)) * int(quant)))
            embed.add_field(name='Minimum total profit:', value=minprofitdisplay, inline=False)
            for nation in acceptedbynations:
                con = sqlite3.Connection('tradehistory.db')
                con.execute('INSERT INTO tradehistory VALUES (?, ?, ?, ?)', (int(nation[0]), nation[1], float(minprofit.replace('$', '')), datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
                con.commit()
                con.close()
            await trade_channel.send(embed=embed)
            market = self.client.get_cog('Market')
            await market.forceupdatemarket(trade_channel, False)
        else:
            embed.set_author(name=offertype.capitalize() + ' ' + str(quant) + ' ' + rs + ' at $' + str(ppu))
            embed.add_field(name='N/A', value='Couldn\'t connect to API RIP', inline=False)
            embed.add_field(name='Trade offered by:', value='https://politicsandwar.com/nation/id=' + str(nationid), inline=False)
            minprofit = '$' + str(abs((int(ppu) - int(otherppu)) * int(quant)))
            minprofitdisplay = '${:,.0f}'.format(abs((int(ppu) - int(otherppu)) * int(quant)))
            embed.add_field(name='Minimum total profit:', value=minprofitdisplay, inline=False)
            await trade_channel.send(embed=embed)
            market = self.client.get_cog('Market')
            await market.forceupdatemarket(trade_channel, False)

    @loop(seconds=0)
    async def trademonitor(self):
        await self.client.wait_until_ready()
        global subscription, trade_already_monitored, trade_time_already_monitored
        if subscription is None or trade_channel is None:
            return
        role = '@here'
        async for trade in subscription:
            accepted = trade.accepted
            sender_id = trade.sender_id
            buy_or_sell = trade.buy_or_sell
            if not accepted and trade.type == pnwkit.TradeType.GLOBAL:
                rs = trade.offer_resource
                if buy_or_sell == 'buy':
                    highestbuy = trade.price
                    highestbuynum = trade.offer_amount
                    highestbuynation = 'Nation ' + str(sender_id)
                    buynationid = sender_id
                    if abs(highestbuy - highbuy[rs]) * highestbuynum >= 250000 and highestbuy >= highbuy[rs] * 1.20 and highestbuy >= lowsell[rs] and (highbuy[rs] != 0 or lowsell[rs] != 0):
                        checkstr = highestbuynation + str(highestbuy)
                        if checkstr not in trade_already_monitored:
                            trade_already_monitored.append(checkstr)
                            trade_time_already_monitored.append(datetime.now())
                            urlpage = 'https://politicsandwar.com/index.php?id=26&display=world&resource1=' + rs + '&buysell=buy&ob=price&od=DEF&maximum=5&minimum=0&search=Go'
                            await trade_channel.send(role + ' ' + highestbuynation + ' is buying ' + str(highestbuynum) + ' ' + rs + ' for **$' + str(highestbuy) + '** ppu. Last measured buy price was **$' + str(highbuy[rs]) + '** ppu. For reference, last measured sell price was **$' + str(lowsell[rs]) + '** ppu.\n' + urlpage)
                            asyncio.create_task(self.traderesult(rs, 'buy', highestbuynum, buynationid, highestbuy, highbuy[rs]))
                elif buy_or_sell == 'sell':
                    lowestsell = trade.price
                    lowestsellnum = trade.offer_amount
                    lowestsellnation = 'Nation ' + str(sender_id)
                    sellnationid = sender_id
                    if abs(lowestsell - highbuy[rs]) * lowestsellnum >= 250000 and lowestsell <= lowsell[rs] * 0.80 and lowestsell <= highbuy[rs] and (highbuy[rs] != 0 or lowsell[rs] != 0):
                        checkstr = lowestsellnation + str(lowestsell)
                        if checkstr not in trade_already_monitored:
                            trade_already_monitored.append(checkstr)
                            trade_time_already_monitored.append(datetime.now())
                            urlpage = 'https://politicsandwar.com/index.php?id=26&display=world&resource1=' + rs + '&buysell=sell&ob=price&od=DEF&maximum=5&minimum=0&search=Go'
                            await trade_channel.send(role + ' ' + lowestsellnation + ' is selling ' + str(lowestsellnum) + ' ' + rs + ' for **$' + str(lowestsell) + '** ppu. Last measured sell price was **$' + str(lowsell[rs]) + '** ppu. For reference, last measured buy price was **$' + str(highbuy[rs]) + '** ppu.\n' + urlpage)
                            asyncio.create_task(self.traderesult(rs, 'sell', lowestsellnum, sellnationid, lowestsell, highbuy[rs]))

    @loop(seconds=3600)
    async def check_no_captcha(self):
        await self.client.wait_until_ready()
        try:
            async with aiohttp.ClientSession() as session:
                payload = {'email': config.EMAIL, 'password': config.PASSWORD, 'loginform': 'login'}
                async with session.post('https://politicsandwar.com/login/', data=payload):
                    url = 'https://politicsandwar.com/index.php?id=90&display=world&resource1=credits&buysell=sell&ob=price&od=DEF&maximum=50&minimum=0&search=Go'
                    async with session.get(url) as r:
                        text = await r.read()
                        if 'https://politicsandwar.com/human/' in text.decode('utf-8'):
                            error_channel = self.client.get_channel(config.error_channel_id)
                            await error_channel.send(f'Captcha detected! {url}')
                        else:
                            print(datetime.now().strftime('%Y-%m-%d %H:%M:%S') + ' - No captcha detected.')
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
            await print_and_format_error(self.client, traceback.format_exc())
            pass

    @loop(seconds=300)
    async def trademonitorclean(self):
        await self.client.wait_until_ready()
        global trade_already_monitored, trade_time_already_monitored
        while len(trade_time_already_monitored) > 0 and datetime.now() - trade_time_already_monitored[0] > timedelta(0.2):
            trade_already_monitored.pop(0)
            trade_time_already_monitored.pop(0)

    @loop(seconds=7200)
    async def automaticwarchannelupdate(self):
        await self.client.wait_until_ready()
        try:
            await updateallwarchannels(self.client)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
            await print_and_format_error(self.client, traceback.format_exc())
            pass

    @loop(seconds=172800)
    async def warmonitor(self):
        await self.client.wait_until_ready()
        channel = self.client.get_channel(config.alliance_war_monitor_channel_id)
        try:
            alliancesjson, return_val, _ = await execute_query('alliances', 'id: ' + str([int(alliance) for alliance in config.ALLIANCES]), config.V3_API_KEY)
            if len(alliancesjson) == 0:
                self.warmonitor.change_interval(seconds=172800)
                await channel.send('No Current Wars!')
            elif return_val == 0:
                self.warmonitor.change_interval(seconds=43200)
                await channel.send('Current Wars:')
                for alliance in alliancesjson:
                    for war in alliance['wars']:
                        off_nation = war['attacker']['nation_name']
                        off_id = war['attacker']['id']
                        off_allianceid = war['attacker']['alliance']['id'] if war['attacker']['alliance'] is not None else 'N/A'
                        off_alliance = war['attacker']['alliance']['name'] if war['attacker']['alliance'] is not None else 'N/A'
                        off_soldiers = war['attacker']['soldiers']
                        off_tanks = war['attacker']['tanks']
                        off_planes = war['attacker']['aircraft']
                        off_ships = war['attacker']['ships']
                        off_spies = war['attacker']['spies']
                        off_maps = war['att_points']
                        off_resistance = war['att_resistance']
                        def_nation = war['defender']['nation_name']
                        def_id = war['defender']['id']
                        def_allianceid = war['defender']['alliance']['id'] if 'alliance' in war['defender'] and war['defender']['alliance'] is not None else 'N/A'
                        def_alliance = war['defender']['alliance']['name'] if 'alliance' in war['defender'] and war['defender']['alliance'] is not None else 'N/A'
                        def_soldiers = war['defender']['soldiers']
                        def_tanks = war['defender']['tanks']
                        def_planes = war['defender']['aircraft']
                        def_ships = war['defender']['ships']
                        def_spies = war['defender']['spies']
                        def_maps = war['def_points']
                        def_resistance = war['def_resistance']
                        val1 = '[' + off_nation + '](https://politicsandwar.com/nation/id=' + str(off_id) + ') [[' + off_alliance + ']](https://politicsandwar.com/alliance/id=' + off_allianceid + ') | ' + str(off_soldiers) + ' <:pnwsoldier:804548271082831912> '  + str(off_tanks) + ' <:pnwtank:804548271720759316> ' + str(off_planes) + ' <:pnwplane:804548270789623852> ' + str(off_ships) + ' <:pnwship:804548270999076904> ' + str(off_spies) + ' <:pnwspy:1156821250186936340> | ' + str(off_maps) + ' MAPs ' + str(off_resistance) + ' res'
                        val2 = '[' + def_nation + '](https://politicsandwar.com/nation/id=' + str(def_id) + ') [[' + def_alliance + ']](https://politicsandwar.com/alliance/id=' + def_allianceid + ') | ' + str(def_soldiers) + ' <:pnwsoldier:804548271082831912> '  + str(def_tanks) + ' <:pnwtank:804548271720759316> ' + str(def_planes) + ' <:pnwplane:804548270789623852> ' + str(def_ships) + ' <:pnwship:804548270999076904> ' + str(def_spies) + ' <:pnwspy:1156821250186936340> | ' + str(def_maps) + ' MAPs ' + str(def_resistance) + ' res'
                        await channel.send(val1 + '\nVS\n' + val2)
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
            await print_and_format_error(self.client, traceback.format_exc())
            pass

    @loop(seconds=120)
    async def rsscolormonitor(self):
        global low_on_rss, out_of_rss, not_on_green, not_on_green_time, almost_gray, almost_gray_time
        await self.client.wait_until_ready()
        rsschannel = self.client.get_channel(config.alliance_rss_monitor_channel_id)
        colorchannel = self.client.get_channel(config.alliance_color_monitor_channel_id)
        try:
            while len(not_on_green_time) > 0 and datetime.now() - not_on_green_time[0] > timedelta(1):
                not_on_green.pop(0)
                not_on_green_time.pop(0)
            while len(almost_gray_time) > 0 and datetime.now() - almost_gray_time[0] > timedelta(1):
                almost_gray.pop(0)
                almost_gray_time.pop(0)
            nationsjson, return_val, _ = await execute_query('alliances', 'id: ' + str([int(alliance) for alliance in config.ALLIANCES]), config.OBLIVION_KEY)
            if return_val == 0:
                for nation in nationsjson[0]['nations']:
                    nationname = nation['nation_name']
                    nationid = int(nation['id'])
                    try:
                        nationping = config.pings_ob[config.ids_ob.index(nationid)]
                    except ValueError:
                        continue
                    uranium = nation['uranium']
                    food = nation['food']
                    color = nation['color']
                    last_active = datetime.strptime(nation['last_active'], '%Y-%m-%dT%H:%M:%S+00:00')
                    midnight = last_active.replace(hour=0, minute=0, second=0, microsecond=0)
                    time_until_midnight = midnight - last_active
                    if time_until_midnight.total_seconds() <= 0:
                        time_until_midnight += timedelta(days=1)
                    rounded_datetime = last_active + time_until_midnight
                    daysinactive = (datetime.now(timezone.utc).replace(tzinfo=None) - rounded_datetime).total_seconds() / 60 / 60 / 24
                    if (uranium <= 300 or food <= 5000) and nationname not in low_on_rss:
                        await rsschannel.send(nationname + ' short on resources. Uranium: ' + str(uranium) + ' | Food: ' + str(food) + ' ' + nationping)
                        low_on_rss.append(nationname)
                    elif (uranium > 300 and food > 5000) and nationname in low_on_rss:
                        await rsschannel.send(nationname + ' resources refilled. Uranium: ' + str(uranium) + ' | Food: ' + str(food))
                        low_on_rss.remove(nationname)
                    if (uranium == 0 or food == 0) and nationname not in out_of_rss:
                        await rsschannel.send(nationname + ' out of resources. Uranium: ' + str(uranium) + ' | Food: ' + str(food) + ' ' + nationping)
                        out_of_rss.append(nationname)
                    elif (uranium > 0 and food > 0) and nationname in out_of_rss:
                        await rsschannel.send(nationname + ' resources refilled. Uranium: ' + str(uranium) + ' | Food: ' + str(food))
                        out_of_rss.remove(nationname)
                    if color != 'green' and nationname not in not_on_green:
                        await colorchannel.send(nationname + ' is off green: currently on ' + color + '.')
                        not_on_green.append(nationname)
                        not_on_green_time.append(datetime.now())
                    elif color == 'green' and nationname in not_on_green:
                        await colorchannel.send(nationname + ' has switched back to green.')
                        temp_index = not_on_green.index(nationname)
                        del not_on_green[temp_index]
                        del not_on_green_time[temp_index]
                    if daysinactive >= 4.5 and daysinactive < 5 and color == 'green' and nationname not in almost_gray:
                        await colorchannel.send(nationname + ' is close to being inactive enough to switch to gray.')
                        almost_gray.append(nationname)
                        almost_gray_time.append(datetime.now())
                    elif daysinactive < 4.5 and color == 'green' and nationname in almost_gray:
                        await colorchannel.send(nationname + ' has logged in to avoid switching to gray.')
                        temp_index = almost_gray.index(nationname)
                        del almost_gray[temp_index]
                        del almost_gray_time[temp_index]
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
            await print_and_format_error(self.client, traceback.format_exc())
            pass

    @loop(seconds=60)
    async def bankmonitor(self):
        await self.client.wait_until_ready()
        if bank_monitor_channel is None:
            return
        try:
            recorded = open('recorded.txt', 'r')
            already_monitored = recorded.read().split('\n')
            bank_already_monitored = []
            bank_time_already_monitored = []
            for line in already_monitored:
                if line != '':
                    arr = line.split(' // ')
                    bank_already_monitored.append(arr[0])
                    bank_time_already_monitored.append(datetime.strptime(arr[1], '%Y-%m-%d %H:%M:%S.%f'))
            while len(bank_time_already_monitored) > 0 and datetime.now() - bank_time_already_monitored[0] > timedelta(2):
                bank_already_monitored.pop(0)
                bank_time_already_monitored.pop(0)
            bankjson, return_val, _ = await execute_query('bankrecs', 'or_id: ' + str([int(alliance) for alliance in config.ALLIANCES]), config.V3_API_KEY)
            if return_val == 0:
                for transaction in bankjson:
                    if transaction['sender_type'] == 2 and transaction['receiver_type'] == 2:
                        continue
                    date = datetime.strptime(transaction['date'], '%Y-%m-%dT%H:%M:%S+00:00')
                    note = '' if transaction['note'] == None else transaction['note']
                    sender = None if transaction['sender'] == None else transaction['sender']['nation_name']
                    sender_id = None if transaction['sender'] == None else transaction['sender']['id']
                    receiver = None if transaction['receiver'] == None else transaction['receiver']['nation_name']
                    receiver_id = None if transaction['receiver'] == None else transaction['receiver']['id']
                    if datetime.now() - date <= timedelta(1) and (str(date) + ' ' + str(note) + ' ' + str(sender_id) + ' ' + str(receiver_id)) not in bank_already_monitored:
                        bank_already_monitored.append(str(date) + ' ' + str(note) + ' ' + str(sender_id) + ' ' + str(receiver_id))
                        bank_time_already_monitored.append(date)
                        tradetype = 'Withdraw' if sender == None else 'Deposit'
                        person = receiver if sender == None else sender
                        banker = transaction['banker']['nation_name']
                        money = "${:,.2f}".format(transaction['money'])
                        food = "{:,.2f}".format(transaction['food'])
                        coal = "{:,.2f}".format(transaction['coal'])
                        oil = "{:,.2f}".format(transaction['oil'])
                        uranium = "{:,.2f}".format(transaction['uranium'])
                        lead = "{:,.2f}".format(transaction['lead'])
                        iron = "{:,.2f}".format(transaction['iron'])
                        bauxite = "{:,.2f}".format(transaction['bauxite'])
                        gasoline = "{:,.2f}".format(transaction['gasoline'])
                        munitions = "{:,.2f}".format(transaction['munitions'])
                        steel = "{:,.2f}".format(transaction['steel'])
                        aluminum = "{:,.2f}".format(transaction['aluminum'])
                        embed = discord.Embed(color = discord.Color.green())
                        embed.set_author(name=tradetype + ' -- ' + person)
                        embed.add_field(name='Nation transaction processed by: ' + banker + ' on ' + str(date), value='Note: ' + note + '\n\n' + money + ' ' + food + ' food ' + coal + ' coal ' + oil + ' oil ' + uranium + ' uranium ' + lead + ' lead ' + iron + ' iron ' + bauxite + ' bauxite ' + gasoline + ' gasoline ' + munitions + ' munitions ' + steel + ' steel ' + aluminum + ' aluminum', inline=False)
                        await bank_monitor_channel.send(embed=embed)
                    else:
                        break
                for i in range(0, 2):
                    args = 'id: {}'.format(config.ALLIANCES[i])
                    bankjson, return_val, _ = await execute_query('alliances', args, config.API_KEYS[i])
                    if return_val == 0:
                        for transaction in bankjson[0]['bankrecs']:
                            date = datetime.strptime(transaction['date'], '%Y-%m-%dT%H:%M:%S+00:00')
                            note = '' if transaction['note'] == None else transaction['note']
                            banker = transaction['banker']['nation_name']
                            banker_id = transaction['banker']['id']
                            args = 'id: {}'.format(transaction['receiver_id'])
                            alliancejson, return_val, _ = await execute_query('alliances', args, config.V3_API_KEY)
                            if return_val == 0:
                                alliancename = alliancejson[0]['name']
                                allianceid = alliancejson[0]['id']
                                if datetime.now() - date <= timedelta(1) and (str(date) + ' ' + str(note) + ' ' + str(banker_id) + ' ' + str(allianceid)) not in bank_already_monitored:
                                    bank_already_monitored.append(str(date) + ' ' + str(note) + ' ' + str(banker_id) + ' ' + str(allianceid))
                                    bank_time_already_monitored.append(date)
                                    tradetype = 'Alliance Withdraw' if config.ALLIANCES[i] == transaction['banker']['alliance']['id'] else 'Alliance Deposit'
                                    sendingalliance = transaction['banker']['alliance']['name']
                                    receivingalliance = alliancename
                                    person = banker
                                    money = "${:,.2f}".format(transaction['money'])
                                    food = "{:,.2f}".format(transaction['food'])
                                    coal = "{:,.2f}".format(transaction['coal'])
                                    oil = "{:,.2f}".format(transaction['oil'])
                                    uranium = "{:,.2f}".format(transaction['uranium'])
                                    lead = "{:,.2f}".format(transaction['lead'])
                                    iron = "{:,.2f}".format(transaction['iron'])
                                    bauxite = "{:,.2f}".format(transaction['bauxite'])
                                    gasoline = "{:,.2f}".format(transaction['gasoline'])
                                    munitions = "{:,.2f}".format(transaction['munitions'])
                                    steel = "{:,.2f}".format(transaction['steel'])
                                    aluminum = "{:,.2f}".format(transaction['aluminum'])
                                    embed = discord.Embed(color = discord.Color.green())
                                    embed.set_author(name=tradetype + ' -- ' + person + ' [' + sendingalliance + ' -> ' + receivingalliance + ']')
                                    embed.add_field(name='Alliance transaction processed by: ' + banker + ' on ' + str(date), value='Note: ' + note + '\n\n' + money + ' ' + food + ' food ' + coal + ' coal ' + oil + ' oil ' + uranium + ' uranium ' + lead + ' lead ' + iron + ' iron ' + bauxite + ' bauxite ' + gasoline + ' gasoline ' + munitions + ' munitions ' + steel + ' steel ' + aluminum + ' aluminum', inline=False)
                                    await bank_monitor_channel.send(embed=embed)
                                else:
                                    break
            with open('recorded.txt', 'w') as recorded:
                bank_already_monitored = [x for _, x in sorted(zip(bank_time_already_monitored, bank_already_monitored))]
                bank_time_already_monitored = sorted(bank_time_already_monitored)
                for i in range(len(bank_already_monitored)):
                    recorded.write(str(bank_already_monitored[i]) + ' // ' + bank_time_already_monitored[i].strftime('%Y-%m-%d %H:%M:%S.%f') + '\n')
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
            await print_and_format_error(self.client, traceback.format_exc())
            pass

def setup(client):
    client.add_cog(Market(client))
    client.add_cog(Monitor(client))
