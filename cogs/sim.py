from discord.ext import commands
import random

class Sim(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

    @commands.command(aliases=['res'])
    async def resistance(self, ctx, res=0, *args):
        if res > 100 or res <= 0:
            await ctx.send('Not a valid resistance, please enter a number between 1 and 100.')
            return
        g, a, s, m, n = True, True, True, True, True
        if '-g' in args:
            g = False
        if '-a' in args:
            a = False
        if '-s' in args:
            s = False
        if '-m' in args:
            m = False
        if '-n' in args:
            n = False
        possibilities = []
        shortest = [999] * 101
        ground, airstrike, naval, missile, nuke = 0, 0, 0, 0, 0
        def fight(res):
            nonlocal possibilities, ground, airstrike, naval, missile, nuke, g, a, s, m, n
            if res <= 0:
                for i in range(0, len(possibilities)):
                    if possibilities[i] == [ground, airstrike, naval, missile, nuke, 3 * ground + 4 * (airstrike + naval) + 8 * missile + 12 * nuke]:
                        return
                possibilities += [[ground, airstrike, naval, missile, nuke, 3 * ground + 4 * (airstrike + naval) + 8 * missile + 12 * nuke]]
                return
            if shortest[res] > 3 * ground + 4 * (airstrike + naval) + 8 * missile + 12 * nuke:
                shortest[res] = 3 * ground + 4 * (airstrike + naval) + 8 * missile + 12 * nuke
            else:
                return
            if g:
                ground += 1
                fight(res - 10)
                ground -= 1
            if a:
                airstrike += 1
                fight(res - 12)
                airstrike -= 1
            if s:
                naval += 1
                fight(res - 14)
                naval -= 1
            if m:
                missile += 1
                fight(res - 18)
                missile -= 1
            if n:
                nuke += 1
                fight(res - 25)
                nuke -= 1
        fight(int(res))
        possibilities.sort(key = lambda x: x[5])
        possibilities = possibilities[:5]
        output = ''
        if g:
            output += 'Gd\t'
        if a:
            output += 'Ar\t'
        if s:
            output += 'Nv\t'
        if m:
            output += 'Ms\t'
        if n:
            output += 'Nk\t'
        output += 'Turns\n'
        for i in range(0, len(possibilities)):
            output2 = ''
            if g:
                output2 += str(possibilities[i][0]) + '\t'
            if a:
                output2 += str(possibilities[i][1]) + '\t'
            if s:
                output2 += str(possibilities[i][2]) + '\t'
            if m:
                output2 += str(possibilities[i][3]) + '\t'
            if n:
                output2 += str(possibilities[i][4]) + '\t'
            output += output2 + str(possibilities[i][5]) + '\n'
        output = output.strip().expandtabs(4)
        await ctx.send('Fastest way to beige with ' + str(res) + ' resistance:\n```css\n' + output + '```')

    @commands.command(aliases=['longres', 'slowres'])
    async def longwar(self, ctx, res=0, *args):
        if res > 100 or res <= 0:
            await ctx.send('Not a valid resistance, please enter a number between 1 and 100.')
            return
        g, a, s, m, n = True, True, True, False, False
        if '-g' in args:
            g = False
        if '-a' in args:
            a = False
        if '-s' in args:
            s = False
        if '+m' in args:
            m = True
        if '+n' in args:
            n = True
        possibilities = []
        longest = [-1] * 101
        ground, airstrike, naval, missile, nuke = 0, 0, 0, 0, 0
        def fight(res):
            nonlocal possibilities, ground, airstrike, naval, missile, nuke, g, a, s, m, n
            if res <= 0:
                return
            if res <= 10:
                for i in range(0, len(possibilities)):
                    if possibilities[i] == [ground, airstrike, naval, missile, nuke, 3 * ground + 4 * (airstrike + naval) + 8 * missile + 12 * nuke]:
                        return
                possibilities += [[ground, airstrike, naval, missile, nuke, 3 * ground + 4 * (airstrike + naval) + 8 * missile + 12 * nuke]]
                return
            if longest[res] < 3 * ground + 4 * (airstrike + naval) + 8 * missile + 12 * nuke:
                longest[res] = 3 * ground + 4 * (airstrike + naval) + 8 * missile + 12 * nuke
            else:
                return
            if n:
                nuke += 1
                fight(res - 25)
                nuke -= 1
            if m:
                missile += 1
                fight(res - 18)
                missile -= 1
            if a:
                airstrike += 1
                fight(res - 12)
                airstrike -= 1
            if s:
                naval += 1
                fight(res - 14)
                naval -= 1
            if g:
                ground += 1
                fight(res - 10)
                ground -= 1
        fight(int(res))
        possibilities.sort(key = lambda x: x[5], reverse=True)
        possibilities = possibilities[:5]
        output = ''
        if g:
            output += 'Gd\t'
        if a:
            output += 'Ar\t'
        if s:
            output += 'Nv\t'
        if m:
            output += 'Ms\t'
        if n:
            output += 'Nk\t'
        output += 'Turns\n'
        for i in range(0, len(possibilities)):
            output2 = ''
            if g:
                output2 += str(possibilities[i][0]) + '\t'
            if a:
                output2 += str(possibilities[i][1]) + '\t'
            if s:
                output2 += str(possibilities[i][2]) + '\t'
            if m:
                output2 += str(possibilities[i][3]) + '\t'
            if n:
                output2 += str(possibilities[i][4]) + '\t'
            output += output2 + str(possibilities[i][5]) + '\n'
        output = output.strip().expandtabs(4)
        await ctx.send('Slowest way to get just out of beiging with ' + str(res) + ' resistance:\n```css\n' + output + '```')

    #args: population, blitzkrieg, fortify, attackeraircontrol, defenderaircontrol
    #population, -b, -f, -aac, -dac
    @commands.command()
    async def ground(self, ctx, offsoldiers=0, offtanks=0, defsoldiers=0, deftanks=0, *args):
        if str(offsoldiers).isnumeric() and offsoldiers < 50:
            await ctx.send('You need at least 50 soldiers to ground battle.')
            return
        it = 0
        moderate = 0
        pyrrhic = 0
        utter = 0
        offsoldierlosses = 0
        offtanklosses = 0
        defsoldierlosses = 0
        deftanklosses = 0
        planekills = 0
        offval = 0
        defval = 0
        blitzkriegfactor = 1
        fortifyfactor = 1
        deftankmult = 1
        offtankmult = 1
        population = 0
        for arg in args:
            if str(arg).isnumeric():
                population = int(arg)
        if '-b' in args:
            blitzkriegfactor = 1.1
        if '-f' in args:
            fortifyfactor = 1.25
        if '-aac' in args:
            deftankmult = 0.5
        if '-dac' in args:
            offtankmult = 0.5
        for _ in range(10000):
            numwins = 0
            for _ in range(3):
                offsoldierval = (1.75 * offsoldiers) ** (3/4) * random.uniform(0.4, 1)
                offtankval = (40 * offtanks * offtankmult) ** (3/4) * random.uniform(0.4, 1)
                defsoldierval = (1.75 * defsoldiers + population / 400) ** (3/4) * random.uniform(0.4, 1)
                deftankval = (40 * deftanks * deftankmult) ** (3/4) * random.uniform(0.4, 1)
                offval = offsoldierval + offtankval
                defval = defsoldierval + deftankval
                if offval > defval:
                    numwins += 1
                    offsoldierlosses += (1.75 * offsoldiers + 1.75 * defsoldiers) / ((1.75 * offsoldiers) ** (3/4) + (1.75 * defsoldiers) ** (3/4)) * defsoldierval * 0.0084 * fortifyfactor + (40 * offtanks + 40 * deftanks) / ((40 * offtanks) ** (3/4) + (40 * deftanks) ** (3/4) + 0.000000001) * deftankval * 0.0092 * fortifyfactor
                    offtanklosses += (1.75 * offsoldiers + 1.75 * defsoldiers) / ((1.75 * offsoldiers) ** (3/4) + (1.75 * defsoldiers) ** (3/4)) * defsoldierval * 0.0004060606 * fortifyfactor + (40 * offtanks + 40 * deftanks) / ((40 * offtanks) ** (3/4) + (40 * deftanks) ** (3/4) + 0.000000001) * deftankval * 0.00066666666 * fortifyfactor
                    defsoldierlosses += (1.75 * defsoldiers + 1.75 * offsoldiers) / ((1.75 * defsoldiers) ** (3/4) + (1.75 * offsoldiers) ** (3/4)) * offsoldierval * 0.0084 * fortifyfactor + (40 * deftanks + 40 * offtanks) / ((40 * deftanks) ** (3/4) + (40 * offtanks) ** (3/4) + 0.000000001) * offtankval * 0.0092 * fortifyfactor
                    deftanklosses += (1.75 * defsoldiers + 1.75 * offsoldiers) / ((1.75 * defsoldiers) ** (3/4) + (1.75 * offsoldiers) ** (3/4)) * offsoldierval * 0.00043225806 * fortifyfactor + (40 * deftanks + 40 * offtanks) / ((40 * deftanks) ** (3/4) + (40 * offtanks) ** (3/4) + 0.000000001) * offtankval * 0.00070967741 * fortifyfactor
                else:
                    offsoldierlosses += (1.75 * offsoldiers + 1.75 * defsoldiers) / ((1.75 * offsoldiers) ** (3/4) + (1.75 * defsoldiers) ** (3/4)) * defsoldierval * 0.0084 * fortifyfactor + (40 * offtanks + 40 * deftanks) / ((40 * offtanks) ** (3/4) + (40 * deftanks) ** (3/4) + 0.000000001) * deftankval * 0.0092 * fortifyfactor
                    offtanklosses += (1.75 * offsoldiers + 1.75 * defsoldiers) / ((1.75 * offsoldiers) ** (3/4) + (1.75 * defsoldiers) ** (3/4)) * defsoldierval * 0.00043225806 * fortifyfactor + (40 * offtanks + 40 * deftanks) / ((40 * offtanks) ** (3/4) + (40 * deftanks) ** (3/4) + 0.000000001) * deftankval * 0.00070967741 * fortifyfactor
                    defsoldierlosses += (1.75 * defsoldiers + 1.75 * offsoldiers) / ((1.75 * defsoldiers) ** (3/4) + (1.75 * offsoldiers) ** (3/4)) * offsoldierval * 0.0084 * fortifyfactor + (40 * deftanks + 40 * offtanks) / ((40 * deftanks) ** (3/4) + (40 * offtanks) ** (3/4) + 0.000000001) * offtankval * 0.0092 * fortifyfactor
                    deftanklosses += (1.75 * defsoldiers + 1.75 * offsoldiers) / ((1.75 * defsoldiers) ** (3/4) + (1.75 * offsoldiers) ** (3/4)) * offsoldierval * 0.0004060606 * fortifyfactor + (40 * deftanks + 40 * offtanks) / ((40 * deftanks) ** (3/4) + (40 * offtanks) ** (3/4) + 0.000000001) * offtankval * 0.00066666666 * fortifyfactor
            if numwins == 3:
                it += 1
                planekills += offtanks * 0.005025
            elif numwins == 2:
                moderate += 1
                planekills += offtanks * 0.00335
            elif numwins == 1:
                pyrrhic += 1
                planekills += offtanks * 0.001675
            elif numwins == 0:
                utter += 1
        it = '{:.2f}'.format(it / 100)
        moderate = '{:.2f}'.format(moderate / 100)
        pyrrhic = '{:.2f}'.format(pyrrhic / 100)
        utter = '{:.2f}'.format(utter / 100)
        offsoldierlosses = str(round(min(offsoldiers, offsoldierlosses / 10000)))
        offtanklosses = str(round(min(offtanks, offtanklosses / 10000)))
        defsoldierlosses = str(round(min(defsoldiers, defsoldierlosses / 10000)))
        deftanklosses = str(round(min(deftanks, deftanklosses / 10000)))
        defplanelosses = str(round(planekills / 10000))
        warning = ''
        if population == 0:
            warning = '⚠️ Warning: population has not been taken into account, use this at your own risk ⚠️\n'
        await ctx.send('Simulating ' + str(offsoldiers) + ' soldiers and ' + str(offtanks) + ' tanks vs ' + str(defsoldiers) + ' soldiers and ' + str(deftanks) + ' tanks:\n' + warning + 
            '```Immense Triumph:\t' + it + '%\nModerate Victory:\t' + moderate + '%\nPyrrhic Victory:\t' + pyrrhic + '%\nUtter Failure:\t' + utter + '%' +
            '```\n**Average Casualties:**\n```Attacker:\n\t- ' + offsoldierlosses + ' soldiers\n\t- ' + offtanklosses + ' tanks\n\nDefender:\n\t- ' + defsoldierlosses + ' soldiers\n\t- ' + deftanklosses + ' tanks\n\t- ' + defplanelosses + ' planes```')

    #args: blitzkrieg, fortify, targetair, targetsoldiers, targettanks, targetships
    #-b, -f, -air, -soldiers, -tanks, -ships
    @commands.command()
    async def air(self, ctx, offplanes=0, defplanes=0, *args):
        it = 0
        moderate = 0
        pyrrhic = 0
        utter = 0
        soldierkills = 0
        tankkills = 0
        shipkills = 0
        offplanelosses = 0
        defplanelosses = 0
        blitzkriegfactor = 1
        fortifyfactor = 1
        if '-b' in args:
            blitzkriegfactor = 1.1
        if '-f' in args:
            fortifyfactor = 1.25
        targetair = '-air' in args
        targetsoldiers = '-soldiers' in args
        targettanks = '-tanks' in args
        targetships = '-ships' in args
        if not (targetsoldiers or targettanks or targetships):
            targetair = True
        for _ in range(10000):
            numwins = 0
            for _ in range(3):
                offval = (3 * offplanes) ** (3/4) * random.uniform(0.4, 1)
                defval = (3 * defplanes) ** (3/4) * random.uniform(0.4, 1)
                if offval > defval:
                    numwins += 1
                if targetair:
                    offplanelosses += (3 * offplanes + 3 * defplanes) / ((3 * offplanes) ** (3/4) + (3 * defplanes) ** (3/4) + 0.000000001) * defval * 0.01 * fortifyfactor
                    defplanelosses += (3 * offplanes + 3 * defplanes) / ((3 * offplanes) ** (3/4) + (3 * defplanes) ** (3/4) + 0.000000001) * offval * 0.018337 * blitzkriegfactor
                else:
                    offplanelosses += (3 * offplanes + 3 * defplanes) / ((3 * offplanes) ** (3/4) + (3 * defplanes) ** (3/4) + 0.000000001) * defval * 0.015385 * fortifyfactor
                    defplanelosses += (3 * offplanes + 3 * defplanes) / ((3 * offplanes) ** (3/4) + (3 * defplanes) ** (3/4) + 0.000000001) * offval * 0.009091 * blitzkriegfactor
            if numwins == 3:
                it += 1
                if targetsoldiers:
                    soldierkills += (offplanes - defplanes * 0.5) * 35 * random.uniform(0.85, 1.05)
                elif targettanks:
                    tankkills += (offplanes - defplanes * 0.5) * 1.25 * random.uniform(0.85, 1.05)
                elif targetships:
                    shipkills += (offplanes - defplanes * 0.5) * 0.0285 * random.uniform(0.85, 1.05)
            elif numwins == 2:
                moderate += 1
                if targetsoldiers:
                    soldierkills += (offplanes - defplanes * 0.5) * 35 * random.uniform(0.85, 1.05)
                elif targettanks:
                    tankkills += (offplanes - defplanes * 0.5) * 1.25 * random.uniform(0.85, 1.05) * 0.7
                elif targetships:
                    shipkills += (offplanes - defplanes * 0.5) * 0.0285 * random.uniform(0.85, 1.05) * 0.7
            elif numwins == 1:
                pyrrhic += 1
                if targetsoldiers:
                    soldierkills += (offplanes - defplanes * 0.5) * 35 * random.uniform(0.85, 1.05)
                elif targettanks:
                    tankkills += (offplanes - defplanes * 0.5) * 1.25 * random.uniform(0.85, 1.05) * 0.4
                elif targetships:
                    shipkills += (offplanes - defplanes * 0.5) * 0.0285 * random.uniform(0.85, 1.05) * 0.4
            elif numwins == 0:
                utter += 1
        it = '{:.2f}'.format(it / 100)
        moderate = '{:.2f}'.format(moderate / 100)
        pyrrhic = '{:.2f}'.format(pyrrhic / 100)
        utter = '{:.2f}'.format(utter / 100)
        soldierkills = str(round(soldierkills / 10000))
        tankkills = str(round(tankkills / 10000))
        shipkills = str(round(shipkills / 10000))
        offplanelosses = str(min(offplanes, round(offplanelosses / 10000)))
        defplanelosses = str(min(defplanes, round(defplanelosses / 10000)))
        await ctx.send('Simulating ' + str(offplanes) + ' planes vs ' + str(defplanes) + ' planes:\n' +
            '```Immense Triumph:\t' + it + '%\nModerate Victory:\t' + moderate + '%\nPyrrhic Victory:\t' + pyrrhic + '%\nUtter Failure:\t' + utter + '%' +
            '```\n**Average Casualties:**\n```Attacker:\n\t- ' + offplanelosses + ' planes\n\nDefender:\n\t- ' + defplanelosses + ' planes\n\t- ' + soldierkills + ' soldiers\n\t- ' + tankkills + ' tanks\n\t- ' + shipkills + ' ships```')

    #args: blitzkrieg, fortify
    #-b, -f
    @commands.command()
    async def naval(self, ctx, offships=0, defships=0, *args):
        it = 0
        moderate = 0
        pyrrhic = 0
        utter = 0
        offshiplosses = 0
        defshiplosses = 0
        blitzkriegfactor = 1
        fortifyfactor = 1
        if '-b' in args:
            blitzkriegfactor = 1.1
        if '-f' in args:
            fortifyfactor = 1.25
        for _ in range(10000):
            numwins = 0
            for _ in range(3):
                offval = (4 * offships) ** (3/4) * random.uniform(0.4, 1)
                defval = (4 * defships) ** (3/4) * random.uniform(0.4, 1)
                if offval > defval:
                    numwins += 1
                offshiplosses += (4 * offships + 4 * defships) / ((4 * offships) ** (3/4) + (4 * defships) ** (3/4) + 0.000000001) * defval * 0.01375 * fortifyfactor
                defshiplosses += (4 * offships + 4 * defships) / ((4 * offships) ** (3/4) + (4 * defships) ** (3/4) + 0.000000001) * offval * 0.01375 * blitzkriegfactor
            if numwins == 3:
                it += 1
            elif numwins == 2:
                moderate += 1
            elif numwins == 1:
                pyrrhic += 1
            elif numwins == 0:
                utter += 1
        it = '{:.2f}'.format(it / 100)
        moderate = '{:.2f}'.format(moderate / 100)
        pyrrhic = '{:.2f}'.format(pyrrhic / 100)
        utter = '{:.2f}'.format(utter / 100)
        offshiplosses = str(min(offships, round(offshiplosses / 10000)))
        defshiplosses = str(min(defships, round(defshiplosses / 10000)))
        await ctx.send('Simulating ' + str(offships) + ' ships vs ' + str(defships) + ' ships:\n' +
            '```Immense Triumph:\t' + it + '%\nModerate Victory:\t' + moderate + '%\nPyrrhic Victory:\t' + pyrrhic + '%\nUtter Failure:\t' + utter + '%' +
            '```\n**Average Casualties:**\n```Attacker:\n\t- ' + offshiplosses + ' ships\n\nDefender:\n\t- ' + defshiplosses + ' ships```')

    #args: -covert, -arcane, -tactician, -intel, -spies, -terrorize, -soldiers, -tanks, -planes, -ships, -missiles, -nukes
    @commands.command()
    async def spy(self, ctx, offspies=None, defspies=None, level=None, *args):
        try:
            offspies = int(offspies)
            defspies = int(defspies)
            level = int(level)
            if not (offspies >= 0 and offspies <= 60 and defspies >= 0 and defspies <= 60 and level >= 1 and level <= 3):
                await ctx.send('Something was either invalid or out of bounds. Please try again.')
            else:
                safetylevel = 25 * level
                optypes = ['Intel', 'Infra', 'Soldiers', 'Spies', 'Tanks', 'Planes', 'Ships', 'Missiles', 'Nukes']
                factor = [1, 1, 1, 1.5, 1.5, 2, 3, 4, 5]
                finalmultiply = 1
                typespecified = True
                if '-covert' in args:
                    finalmultiply *= 1.15
                if '-arcane' in args:
                    finalmultiply *= 0.85
                elif '-tactician' in args:
                    finalmultiply *= 1.15
                percentchance = 9 * [finalmultiply]
                percentcaught = 9 * [-1]
                percentchance = list(map(lambda x, y: x / y, percentchance, factor))
                for i, percent in enumerate(percentchance[:]):
                    percentchance[i] = (safetylevel + offspies * 100 / (defspies * 3 + 1)) * percent
                    percentchance[i] = min(99, percentchance[i])
                    percentcaught[i] = (1 - percentchance[i] / 102) * 100
                    if '-sn' in args:
                        percentchance[i] *= 0.9
                        percentcaught[i] = min(99, percentcaught[i] * 1.1)
                    percentchance[i] = '{:.2f}'.format(percentchance[i])
                    percentcaught[i] = '{:.2f}'.format(percentcaught[i])
                returnindex = -1
                if '-intel' in args:
                    returnindex = 0
                elif '-terrorize' in args:
                    returnindex = 1
                elif '-soldiers' in args:
                    returnindex = 2
                elif '-spies' in args:
                    returnindex = 3
                elif '-tanks' in args:
                    returnindex = 4
                elif '-planes' in args:
                    returnindex = 5
                elif '-ships' in args:
                    returnindex = 6
                elif '-missiles' in args:
                    returnindex = 7
                elif '-nukes' in args:
                    returnindex = 8
                else:
                    typespecified = False
                if typespecified:
                    await ctx.send('Your **' + optypes[returnindex].lower() + '** spy op success percent is about: ' + percentchance[returnindex] + '% with a ' + percentcaught[returnindex] + '% chance of getting caught.')
                else:
                    message = ''
                    for i in range(9):
                        message += '**' + optypes[i] + ':** ' + percentchance[i] + '% success, ' + percentcaught[i] + '% caught\n'
                    await ctx.send(message.strip())
        except Exception as e:
            print(e)
            await ctx.send('Incorrect argument type or number. Make sure you\'re doing !spy (offspies) (defspies) (level) (extra params).')

def setup(client):
    client.add_cog(Sim(client))
