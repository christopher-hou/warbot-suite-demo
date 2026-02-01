import discord
import aiofiles
import os
from aiocsv import AsyncReader
from pnw_api import execute_query
import config

script_dir = os.path.dirname(os.path.abspath(__file__))

async def print_and_format_error(client, errormessage):
    channel = client.get_channel(config.error_channel_id)
    errormessage = str(errormessage)
    while len(errormessage) > 0:
        maxlen = min(len(errormessage), 2000)
        first2000 = errormessage[:maxlen]
        await channel.send(first2000)
        if maxlen != 2000:
            break
        else:
            errormessage = errormessage[2000:]

def is_float(string):
    try:
        float(string)
        return True
    except ValueError:
        return False

async def removelink(link):
    if link is None:
        return None
    link = str(link)
    return link.replace('https://politicsandwar.com/nation/id=', '')

async def removeaalink(link):
    if link is None:
        return None
    link = str(link)
    return link.replace('https://politicsandwar.com/alliance/id=', '')

async def createblankfile(filename):
    file_path = os.path.join(script_dir, filename)
    with open(file_path, 'w') as f:
        pass

async def createwarembed(ids_list):
    embed = discord.Embed(title = 'Nations Involved', color = discord.Color.green())
    args = 'id: {}'.format(str(ids_list).replace('\'', ''))
    usersjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
    if return_val >= 2:
        return -2, -2
    elif return_val == 1 or len(usersjson) == 0:
        return -1, -1
    elif return_val == 0:
        targetnation = None
        inawar = False
        for nationid in ids_list:
            for userjson in usersjson:
                if int(userjson['id']) == int(nationid):
                    nationname = userjson['nation_name']
                    if nationid == ids_list[0]:
                        targetnation = nationname
                    name = userjson['leader_name']
                    alliance = userjson['alliance']['name'] if userjson['alliance'] is not None else 'None'
                    score = str(userjson['score'])
                    cities = str(userjson['num_cities'])
                    infra = 0
                    for city in userjson['cities']:
                        infra += city['infrastructure']
                    infra = str(infra)
                    infrapercity = str(round(float(infra) / int(cities)))
                    beige = str(userjson['beige_turns'])
                    soldiers = str(userjson['soldiers'])
                    tanks = str(userjson['tanks'])
                    planes = str(userjson['aircraft'])
                    ships = str(userjson['ships'])
                    missiles = str(userjson['missiles'])
                    nukes = str(userjson['nukes'])
                    spies = str(userjson['spies'])
                    if nationid == ids_list[0]:
                        can_spy = '✅' if userjson['espionage_available'] else '❌'
                    else:
                        if userjson['spy_attacks'] is None:
                            can_spy = ':question:'
                        elif userjson['spy_attacks'] != 2:
                            can_spy = '✅'
                        else:
                            can_spy = '❌'
                    val1 = score + ' ns | ' + cities + ' cities | ' + infrapercity + ' infra avg | ' + beige + ' beige turns'
                    val2 = soldiers + ' <:pnwsoldier:804548271082831912> | '  + tanks + ' <:pnwtank:804548271720759316> | ' + planes + ' <:pnwplane:804548270789623852> | ' + ships + ' <:pnwship:804548270999076904> | ' + spies + ' <:pnwspy:1156821250186936340>' + can_spy + ' | ' + missiles + ' 🚀 | ' + nukes + ' :radioactive:'
                    embed.add_field(name='------------' + nationname + '------------', value='[' + name + ']' + '(https://politicsandwar.com/nation/id=' + str(nationid) + ') | ' + alliance + '\n**Information**\n' + val1+'\n\n'+val2, inline=False)
                    if nationid != ids_list[0]:
                        friendlymaps = 'n/a'
                        enemymaps = 'n/a'
                        friendlyresistance = 'n/a'
                        enemyresistance = 'n/a'
                        for war in userjson['wars']:
                            nation1 = war['attacker']['nation_name']
                            nation2 = war['defender']['nation_name']
                            warid = war['id']
                            if nation1 is not None and targetnation is not None and targetnation in nation1:
                                friendlymaps = war['def_points']
                                enemymaps = war['att_points']
                                friendlyresistance = war['def_resistance']
                                enemyresistance = war['att_resistance']
                                break
                            elif nation2 is not None and targetnation is not None and targetnation in nation2:
                                friendlymaps = war['att_points']
                                enemymaps = war['def_points']
                                friendlyresistance = war['att_resistance']
                                enemyresistance = war['def_resistance']
                                break
                        inawar = inawar or friendlymaps != 'n/a'
                        embed.add_field(name='War Information', value=str(friendlymaps) + ' MAPs ' + str(friendlyresistance) + ' resistance vs. ' + str(enemymaps) + ' MAPs ' + str(enemyresistance) + ' resistance', inline=False)
                        break
        return embed, inawar

async def editwarchannelembed(client, channelid, messageid, ids_list):
    channel = client.get_channel(int(channelid))
    if channel is None:
        return
    message = await channel.fetch_message(int(messageid))
    embed, inawar = await createwarembed(ids_list)
    if embed == -1 and inawar == -1:
        await channel.send('None of the nations here seem to exist!')
        return
    elif embed == -2 and inawar == -2:
        await channel.send('API ded when refreshing war, feel free to try again with !updateall')
        return
    await message.edit(embed=embed)
    if not inawar:
        await channel.send('No active wars currently being monitored here.')

async def updatewarchannel(client, targetchannelid):
    async with aiofiles.open('warchannels.csv', mode='r', newline='') as csvfile:
        channels = AsyncReader(csvfile, delimiter=',')
        async for row in channels:
            if len(row) > 0:
                channelid = row[0]
                if str(targetchannelid) == str(channelid):
                    messageid = row[1]
                    ids_list = row[2].split('/')
                    await editwarchannelembed(client, channelid, messageid, ids_list)

async def updateallwarchannels(client):
    async with aiofiles.open('warchannels.csv', mode='r', newline='') as csvfile:
        channels = AsyncReader(csvfile, delimiter=',')
        async for row in channels:
            if len(row) > 0:
                channelid = row[0]
                messageid = row[1]
                ids_list = row[2].split('/')
                await editwarchannelembed(client, channelid, messageid, ids_list)

async def lootmultiplier(winner_warpolicy, winner_ape, loser_warpolicy, wartype, attackeriswinner):
    basemultiplier = 1
    if winner_warpolicy.lower() == 'attrition':
        basemultiplier -= 0.2
    elif winner_warpolicy.lower() == 'pirate':
        basemultiplier += 0.4
    if loser_warpolicy.lower() == 'turtle':
        basemultiplier += 0.2
    elif loser_warpolicy.lower() == 'moneybags':
        basemultiplier -= 0.4
    elif loser_warpolicy.lower() == 'guardian':
        basemultiplier += 0.2
    if wartype.lower() == 'attrition':
        if attackeriswinner:
            basemultiplier *= 0.25
        else:
            basemultiplier *= 0.5
    elif wartype.lower() == 'ordinary':
        basemultiplier *= 0.5
    elif wartype.lower() == 'raid':
        basemultiplier *= 1
    if winner_ape:
        basemultiplier *= 1.1
    return basemultiplier / 10
