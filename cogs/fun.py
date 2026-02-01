import discord
from discord.ext import commands
import aiohttp, json, re, random, csv, pytz
import sys, os
from datetime import datetime, time
from pnw_api import execute_query
from helper import *
import config

class Fun(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_message(self, message):
        channel = message.channel
        if message.author.bot:
            return
        elif channel.id == 882089771780935731:
            if message.content.replace('<:warbot:859558384319725579>', '').strip() != '' or message.attachments:
                await message.delete()
                return
        elif channel.id == 882090130016436286:
            if message.content.replace('<:romaxyayyy:800070291438305311>', '').strip() != '' or message.attachments:
                await message.delete()
                return
        elif '<:warbot:859558384319725579>' in message.content:
            emoji = self.client.get_emoji(859558384319725579)
            await message.add_reaction(emoji)
        elif 'erm' in message.content.lower() or 'what the deuce' in message.content.lower() or 'what the flip' in message.content.lower():
            await message.channel.send('https://media.discordapp.net/stickers/1071622032581726228.webp?size=160')
        elif message.content == '!m3':
            await self.mthree(message)

    @commands.command()
    async def ping(self, ctx):
        await ctx.send('Pong!')

    @commands.command()
    async def cat(self, ctx):
        embed = discord.Embed(color = discord.Color.green())
        async with aiohttp.ClientSession() as session:
            async with session.get('https://api.thecatapi.com/v1/images/search') as r:
                text = await r.read()
                catpic = json.loads(text)[0]['url']
                embed.set_image(url=catpic)
                await ctx.send(embed=embed)

    @commands.command()
    async def dog(self, ctx):
        embed = discord.Embed(color = discord.Color.green())
        embed.set_image(url='https://i.imgur.com/rb6WY9V.png')
        embed.add_field(name='Shame on you', value='Don\'t talk to me or my son or my son\'s son or my son\'s son\'s son ever again ' + ctx.author.mention, inline=False)
        await ctx.send(embed=embed)

    @commands.command()
    async def catmeme(self, ctx):
        channel = self.client.get_channel(928074770015207494)
        allmes = []
        async for message in channel.history(limit=500):
            if message.embeds:
                allmes.append(message)
        randoms = random.choice(allmes).content
        await ctx.send(randoms)

    @commands.command()
    async def tifa(self, ctx):
        await ctx.send('<:tifa_peek:782459516976496660>')

    @commands.command()
    async def romax(self, ctx):
        embed = discord.Embed(color = discord.Color.green())
        async with aiohttp.ClientSession() as session:
            async with session.get('https://pixabay.com/api/?key=19773034-733fcbe455671934d5de1f118&q=squirrel&image_type=photo&per_page=200') as r:
                text = await r.read()
                squirrelpic = json.loads(text)['hits'][random.randint(0, 199)]['webformatURL']
                embed.set_image(url=squirrelpic)
                await ctx.send(embed=embed)

    @commands.command()
    async def yang(self, ctx):
        embed = discord.Embed(color = discord.Color.green())
        embed.set_image(url='https://cdn.discordapp.com/attachments/777416075230838824/989392506825351178/unknown.png')
        await ctx.send(embed=embed)

    @commands.command()
    async def mthree(self, ctx):
        embed = discord.Embed(color = discord.Color.green())
        embed.set_image(url='https://i.ibb.co/LPGkqj0/m3.jpg')
        await ctx.channel.send(embed=embed)

    @commands.command()
    async def kyubnyan(self, ctx, nationid):
        if nationid is None:
            await ctx.send('Not enough arguments. Make sure you\'re doing !kyubnyan [id].')
            return
        nationid = await removelink(nationid)
        args = 'id: {}'.format(nationid)
        nationsjson, return_val, _ = await execute_query('nations', args, config.V3_API_KEY)
        if return_val >= 2:
            await ctx.send('Page loading failed, please try again...')
        elif return_val == 1 or len(nationsjson) == 0:
            await ctx.send('Nation ID ' + str(nationid) + ' does not exist!')
        elif return_val == 0:
            nation = nationsjson[0]
            barracks = 0
            factories = 0
            hangars = 0
            drydocks = 0
            for city in nation['cities']:
                barracks += city['barracks']
                factories += city['factory']
                hangars += city['hangar']
                drydocks += city['drydock']
            prop_bureau_modifier = 1
            if nation['propaganda_bureau']:
                prop_bureau_modifier = 1.1
            buy_dict = {
                "soldiers": round(min(nation['population'] / (20 / 3), barracks * 3000) / 3 * prop_bureau_modifier),
                "tanks": round(min(nation['population'] / (200 / 3), factories * 250) / 5 * prop_bureau_modifier),
                "aircraft": round(min(nation['population'] / 1000, hangars * 15) / 5 * prop_bureau_modifier),
                "ships": round(min(nation['population'] / 10000, drydocks * 5) / 5 * prop_bureau_modifier),
            }
            await ctx.send("Daily Rebuy For {}:\n\n" \
                            "Soldiers: {:,} (${:,})\n" \
                            "Tanks: {:,} (${:,} and {:,} steel)\n" \
                            "Aircraft: {:,} (${:,} and {:,} aluminum)\n" \
                            "Ships: {:,} (${:,} and {:,} steel)".\
                format(nation['leader_name'], buy_dict["soldiers"], buy_dict["soldiers"] * 5, buy_dict["tanks"],
                        buy_dict["tanks"] * 60, buy_dict["tanks"] * 0.5, buy_dict["aircraft"], buy_dict["aircraft"] * 4000,
                        buy_dict["aircraft"] * 5, buy_dict["ships"], buy_dict["ships"] * 50000, buy_dict["ships"] * 30))

    @commands.command()
    async def moo(self, ctx):
        tz = pytz.timezone('Europe/Moscow')
        dt_moscow = datetime.now(tz)
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        months = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
        time_str = dt_moscow.strftime('%I:%M %p')
        day_str = days[dt_moscow.weekday()]
        month_str = months[dt_moscow.month]
        day = dt_moscow.day
        suffix = 'th'
        if 4 <= day <= 20 or 24 <= day <= 30:
            suffix = 'th'
        else:
            suffix = ['st', 'nd', 'rd'][day % 10 - 1]
        result = f"It is currently {time_str} on {day_str}, {month_str} {day}{suffix}, {dt_moscow.year} in Moscow."
        await ctx.send(result)

    @commands.command()
    async def m8b(self, ctx, question=None):
        response_list = ["As I see it, yes", "Yes", "No", "Very likely", "Not even close", "Maybe", "Very unlikely", "YM told me yes", "YM told me no", "Ask again later", "Better not tell you now", "Concentrate and ask again", "Don't count on it", " It is certain", "My sources say no", "Outlook good", "You may rely on it", "Very Doubtful", "Without a doubt"]
        num = random.randint(0, len(response_list) - 1)
        await ctx.send(response_list[num])

    @commands.command()
    async def roll(self, ctx, sides=None):
        try:
            if int(sides) <= 0:
                raise Exception("Needs to be a positive integer.")
        except Exception as e:
            await ctx.send('Not a rollable number!')
            return
        await ctx.send('You rolled a ' + str(random.randint(1, int(sides.replace('d', '')))) + '!')

    @commands.command()
    async def convert(self, ctx, tempstr=None):
        degree = temp = ''
        if tempstr != None:
            degree = tempstr[-1]
            temp = tempstr[:-1]
        if degree.lower() == 'f' and is_float(temp):
            if (float(temp) < -459.67):
                await ctx.send('This isn\'t a real temperature lol')
            else:
                converted_c = round((float(temp) - 32) * 5 / 9, 1)
                converted_k = round(float(converted_c) + 273.15, 1)
                converted_r = round(float(temp) + 459.67, 1)
                await ctx.send(tempstr + ' is about ' + str(converted_c) + 'C, ' + str(converted_k) + 'K, and ' + str(converted_r) + 'R.')
        elif degree.lower() == 'c' and is_float(temp):
            if (float(temp) < -273.15):
                await ctx.send('This isn\'t a real temperature lol')
            else:
                converted_f = round(float(temp)* 9 / 5 + 32, 1)
                converted_k = round(float(temp) + 273.15, 1)
                converted_r = round(float(converted_f) + 459.67, 1)
                await ctx.send(tempstr + ' is about ' + str(converted_f) + 'F, ' + str(converted_k) + 'K, and ' + str(converted_r) + 'R.')
        elif degree.lower() == 'k' and is_float(temp):
            if (float(temp) < 0):
                await ctx.send('This isn\'t a real temperature lol')
            else:
                converted_c = round(float(temp) - 273.15, 1)
                converted_f = round(float(converted_c) * 9 / 5 + 32, 1)
                converted_r = round(float(converted_f) + 459.67, 1)
                await ctx.send(tempstr + ' is about ' + str(converted_c) + 'C, ' + str(converted_f) + 'F, and ' + str(converted_r) + 'R.')
        elif degree.lower() == 'r' and is_float(temp):
            if (float(temp) < 0):
                await ctx.send('This isn\'t a real temperature lol')
            else:
                converted_f = round(float(temp) - 459.67, 1)
                converted_c = round((float(converted_f) - 32) * 5 / 9, 1)
                converted_k = round(float(converted_c) + 273.15, 1)
                await ctx.send(tempstr + ' is about ' + str(converted_c) + 'C, ' + str(converted_f) + 'F, and ' + str(converted_k) + 'K.')
        else:
            await ctx.send('Not a valid temperature. Valid example: !convert 69C, !convert 420F, !convert 666K, !convert 911R')

    @commands.command()
    async def remindme(self, ctx, arg=None, *args):
        def converttime(arg):
            try:
                if re.search(r'(\d+y)', arg):
                    numyears = int(re.search(r'(\d+)y', arg).group(1))
                    arg = arg.replace(str(numyears) + 'y', '')
                else:
                    numyears = 0
                if re.search(r'(\d+M)', arg):
                    nummonths = int(re.search(r'(\d+)M', arg).group(1))
                    arg = arg.replace(str(nummonths) + 'M', '')
                else:
                    nummonths = 0
                if re.search(r'(\d+w)', arg):
                    numweeks = int(re.search(r'(\d+)w', arg).group(1))
                    arg = arg.replace(str(numweeks) + 'w', '')
                else:
                    numweeks = 0
                if re.search(r'(\d+d)', arg):
                    numdays = int(re.search(r'(\d+)d', arg).group(1))
                    arg = arg.replace(str(numdays) + 'd', '')
                else:
                    numdays = 0
                if re.search(r'(\d+h)', arg):
                    numhours = int(re.search(r'(\d+)h', arg).group(1))
                    arg = arg.replace(str(numhours) + 'h', '')
                else:
                    numhours = 0
                if re.search(r'(\d+m)', arg):
                    numminutes = int(re.search(r'(\d+)m', arg).group(1))
                    arg = arg.replace(str(numminutes) + 'm', '')
                else:
                    numminutes = 0
                if re.search(r'(\d+s)', arg):
                    numseconds = int(re.search(r'(\d+)s', arg).group(1))
                    arg = arg.replace(str(numseconds) + 's', '')
                else:
                    numseconds = 0
                return numyears, nummonths, numweeks, numdays, numhours, numminutes, numseconds, arg
            except Exception as e:
                return 0, 0, 0, 0, 0, 0, 0, arg
        def timetoseconds(numyears, nummonths, numweeks, numdays, numhours, numminutes, numseconds):
            totalseconds = 0
            totalseconds += numyears * 31536000
            totalseconds += nummonths * 2592000
            totalseconds += numweeks * 604800
            totalseconds += numdays * 86400
            totalseconds += numhours * 3600
            totalseconds += numminutes * 60
            totalseconds += numseconds
            return totalseconds
        try:
            if arg == None:
                await ctx.send('This command pings you in a specified time with a reminder message. Format:\n- !remindme [time] [reminder]. Input a time in years/months/weeks/days/hours/minutes/seconds (sample time: 1y3M2w1d5h30m15s) or as month/day (3/16)\n- !remindme list [all/me] to list reminders (defaults to me)\n- !remindme remove [id] to remove your reminder with ID from !remindme me')
                return
            elif arg.lower() == 'list':
                if len(args) > 0 and args[0] == 'all':
                    num_reminders = 0
                    reminders_sent = False
                    embed = discord.Embed(color = discord.Color.green())
                    embed.set_author(name='List of All Reminders')
                    with open('remindme.csv', mode='r', newline='') as csvfile:
                        reader = csv.reader(csvfile, delimiter=',')
                        for row in reader:
                            if len(row) > 0:
                                timeset = datetime.strptime(row[2], '%Y-%m-%d %H:%M:%S.%f').replace(microsecond=0)
                                goes_off_in = ""
                                seconds = int(row[3])
                                days, seconds = seconds // 86400, seconds % 86400
                                hours, seconds = seconds // 3600, seconds % 3600
                                minutes, seconds = seconds // 60, seconds % 60
                                if days > 0:
                                    goes_off_in += str(int(days)) + 'd'
                                if hours > 0:
                                    goes_off_in += str(int(hours)) + 'h'
                                if minutes > 0:
                                    goes_off_in += str(int(minutes)) + 'm'
                                if seconds > 0:
                                    goes_off_in += str(int(seconds)) + 's'
                                embed.add_field(name=row[1][:200], value='Set by ' + row[0] + ' on ' + str(timeset) + ' to go off in ' + goes_off_in, inline=False)
                                num_reminders += 1
                                if num_reminders == 20:
                                    await ctx.send(embed=embed)
                                    reminders_sent = True
                                    num_reminders = 0
                                    embed = discord.Embed(color = discord.Color.green())
                                    embed.set_author(name='List of All Reminders')
                        if num_reminders > 0:
                            await ctx.send(embed=embed)
                        elif not reminders_sent:
                            await ctx.send('No current reminders!')
                else:
                    num_reminders = 0
                    reminders_sent = False
                    embed = discord.Embed(color = discord.Color.green())
                    embed.set_author(name='List of Your Reminders')
                    with open('remindme.csv', mode='r', newline='') as csvfile:
                        reader = csv.reader(csvfile, delimiter=',')
                        m_id = 0
                        for row in reader:
                            if len(row) > 0:
                                timeset = datetime.strptime(row[2], '%Y-%m-%d %H:%M:%S.%f').replace(microsecond=0)
                                goes_off_in = ""
                                seconds = int(row[3])
                                days, seconds = seconds // 86400, seconds % 86400
                                hours, seconds = seconds // 3600, seconds % 3600
                                minutes, seconds = seconds // 60, seconds % 60
                                if days > 0:
                                    goes_off_in += str(days) + 'd'
                                if hours > 0:
                                    goes_off_in += str(hours) + 'h'
                                if minutes > 0:
                                    goes_off_in += str(minutes) + 'm'
                                if seconds > 0:
                                    goes_off_in += str(seconds) + 's'
                                if row[0].replace('!', '') == ctx.author.mention.replace('!', ''):
                                    embed.add_field(name='ID ' + str(m_id) + ': ' + row[1][:200], value='Set on ' + str(timeset) + ' to go off in ' + goes_off_in, inline=False)
                                    m_id += 1
                                    num_reminders += 1
                                if num_reminders == 20:
                                    await ctx.send(embed=embed)
                                    reminders_sent = True
                                    num_reminders = 0
                                    embed = discord.Embed(color = discord.Color.green())
                                    embed.set_author(name='List of Your Reminders')
                    if num_reminders > 0:
                        await ctx.send(embed=embed)
                    elif not reminders_sent:
                        await ctx.send('No current reminders!')
            elif arg.lower() == 'remove':
                if len(args) > 0 and args[0].isdigit():
                    update = False
                    no_error = True
                    m_id = 0
                    to_write = []
                    try:
                        with open('remindme.csv', mode='r', newline='') as csvfile:
                            reader = csv.reader(csvfile, delimiter=',')
                            for row in reader:
                                if len(row) > 0:
                                    if row[0].replace('!', '') == ctx.author.mention.replace('!', ''):
                                        if m_id == int(args[0]):
                                            update = True
                                            await ctx.send('Found the following reminder to remove: ' + row[1])
                                        else:
                                            to_write.append(row)
                                        m_id += 1
                                    else:
                                        to_write.append(row)
                    except Exception as e:
                        no_error = False
                        exc_type, exc_obj, exc_tb = sys.exc_info()
                        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
                        print(exc_type, fname, exc_tb.tb_lineno)
                        await ctx.send('Ran into an error when trying to remove.')
                    if no_error and update:
                        with open('remindme.csv', mode='w', newline='') as csvfile:
                            transactions = csv.writer(csvfile, delimiter=',')
                            transactions.writerows(to_write)
                            await ctx.send('Reminder has been successfully removed!')
                    else:
                        if m_id == 0:
                            await ctx.send('No current reminders!')
                        else:
                            await ctx.send('Reminder not in current ID range.')
                else:
                    await ctx.send('Please include an ID of the reminder you\'d like to remove. You can get a list of IDs with !remindme list me.')
                    return
            else:
                if len(args) == 0:
                    await ctx.send('Please include a message along with your reminder!')
                    return
                message = args[0]
                for word in args[1:]:
                    message = message + ' ' + word
                numyears, nummonths, numweeks, numdays, numhours, numminutes, numseconds, newarg = converttime(arg)
                if newarg.strip() != '':
                    try:
                        now = datetime.now(pytz.timezone(config.local_tz)).replace(microsecond=0)
                        month, day = arg.split('/')
                        date_thisyear = datetime(now.year, int(month), int(day), tzinfo=pytz.timezone(config.local_tz))
                        date_nextyear = datetime(now.year + 1, int(month), int(day), tzinfo=pytz.timezone(config.local_tz))
                        date_towrite = date_thisyear.date() if date_thisyear.date() >= now.date() else date_nextyear.date()
                        date_towrite = pytz.timezone(config.local_tz).localize(datetime.combine(date_towrite, time.min).replace(microsecond=0))
                        numseconds = int((date_towrite - now).total_seconds())
                        numdays, numseconds = numseconds // 86400, numseconds % 86400
                        numhours, numseconds = numseconds // 3600, numseconds % 3600
                        numminutes, numseconds = numseconds // 60, numseconds % 60
                    except Exception as e:
                        await ctx.send('Full time format not recognized. This command only uses years/months/weeks/days/hours/minutes/seconds (example: 1y3M2w1d5h30m15s) or month/day (3/16).')
                        return
                totalseconds = timetoseconds(numyears, nummonths, numweeks, numdays, numhours, numminutes, numseconds)
                first_word = message.split(' ')[0]
                fw_years, fw_months, fw_weeks, fw_days, fw_hours, fw_minutes, fw_seconds, fw_newarg = converttime(first_word)
                if fw_newarg.strip() == '':
                    recurring = timetoseconds(fw_years, fw_months, fw_weeks, fw_days, fw_hours, fw_minutes, fw_seconds)
                    message = ' '.join(message.split(' ')[1:])
                else:
                    recurring = -1
                with open('remindme.csv', mode='a', newline='') as csvfile:
                    transactions = csv.writer(csvfile, delimiter=',')
                    transactions.writerow([ctx.author.mention, message, datetime.now(), totalseconds, ctx.channel.id, recurring])
                    await ctx.send('Your reminder with message: ' + message + ' has been set in ' + str(totalseconds) + ' seconds!')
        except Exception as e:
            exc_type, exc_obj, exc_tb = sys.exc_info()
            fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
            print(exc_type, fname, exc_tb.tb_lineno)
            await ctx.send('Couldn\'t process the command. Please check the format and try again (example: !remindme 1d5h30m15s Blah)')

def setup(client):
    client.add_cog(Fun(client))
