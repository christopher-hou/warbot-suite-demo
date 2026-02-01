# Warbot Suite - Discord Bot for Politics & War

A comprehensive Discord bot for managing Politics & War alliance operations, including war coordination, market monitoring, and intelligence gathering.

## Command Reference

### General Commands
- `!help` - Shows all available commands
- `!ping` - Check if bot is online
- `!keys` - Show API requests used

### Fun Commands
- `!cat` - Get random cat picture  
- `!dog` - Doesn't get random dog picture  
- `!catmeme` - Posts random media from cat channel  
- `!tifa` - Peeks  
- `!romax` - Shows random squirrel picture  
- `!yang` - Shows Yang meme  
- `!m3` - Shows M3 image  
- `!kyubnyan` - Custom command for Kyubnyan  
- `!moo` - Shows current Moscow time  
- `!m8b` - Magic 8 ball  
- `!roll [numsides]` - Roll a dice  
- `!convert [temp]` - Convert between temperature units  

### Reminder System
- `!remindme [time] [reminder]` - Set a reminder  
  - Format time as `1d5h30m15s` or `3/16` (month/day)  
  - `!remindme list` - View your reminders  
  - `!remindme remove [id]` - Remove a reminder  

### Market & Economy
- `!market` - Get recent market values  
- `!forceupdatemarket` - Force update market prices  
- `!pricehistory [resource] [days]` - Get trade history  
- `!loot [id/link]` - Get estimated loot value  
- `!myloot [copyloot]` - Estimate your loot value  
- `!spyopval [copyspyop]` - Estimate spy op value  
- `!lootval [copylootmessage]` - Estimate loot message value  
- `!banklootval [copybanklootmessage]` - Estimate bank loot value  
- `!lootlist [waridlist]` - Get total loot value from wars  
- `!tradesnipeleaderboard [days]` - Show trade snipe leaderboard  

### Nation Intelligence
- `!unitscore` - Get score formula  
- `!whois [idlist/linklist]` - Get nation info  
- `!nsearch [nationinfo]` - Search nations  
- `!nationrange [id/link or score]` - Get nation range  
- `!spycount [id/link]` - Estimate spies  
- `!spycountaa [aaid/link]` - Estimate alliance spies  
- `!infra [nationscore]` - Find high infra cities  
- `!raid [nationscore]` - Find raid targets  
- `!getpolicy [policy]` - Find nations with policy  
- `!topcities [days]` - Top new cities  
- `!decom [yourid/yourlink] [targetid/targetlink/targetscore]` - Calculates suggested ship and tank totals to decom to reach target score range  
- `!com [yourid/yourlink] [targetid/targetlink/targetscore]` - Calculates suggested unit totals to militarize to reach target score range  
- `!decommmr [startingmmr] [endingmmr] [cities]` - Calculates military changes needed to adjust MMR  

### Alliance Operations
- `!alliancemil [aaidlist/aalinklist]` - Get alliance military info  
- `!alliancemilonly [aaidlist/aalinklist]` - Alliance military without spies  
- `!alliancemilpercent [aaidlist/aalinklist]` - Military improvement %  
- `!alliancespy [defaaidlist/defaalinklist] [offaaidlist/offaalinklist]` - Coalition spy sheet  
- `!offspysheet [aaidlist/aalinklist]` - Offensive spy sheet  
- `!defspysheet [aaidlist/aalinklist]` - Defensive spy sheet  
- `!alliancewars [aaidlist/aalinklist]` - Alliance war info  
- `!defwars [aaidlist/aalinklist]` - Defensive war counter template  
- `!hasproject [aaid] [project]` - Project ownership %  
- `!projectlist [aaid]` - List alliance projects  
- `!beigepercentage aaidlist [numdaysstart] [numdaysend]` - Beige percentage  

### War Simulation
- `!resistance [resistance]` - Fastest beige methods  
  - Options: `-g` (exclude ground), `-a` (exclude air), `-s` (exclude naval), `-m` (exclude missiles), `-n` (exclude nukes)  
- `!longwar [resistance]` - Slowest beige methods  
  - Options: `+m` (include missiles), `+n` (include nukes)  
- `!ground (offsoldiers) (offtanks) (defsoldiers) (deftanks)` - Ground sim  
  - Options: `-b` (blitzkrieg), `-f` (fortified), `-aac` (attacker air control), `-dac` (defender air control)  
- `!air (offplanes) (defplanes)` - Air sim  
  - Options: `-b` (blitzkrieg), `-f` (fortified), `-soldiers`, `-air`, `-tanks`, `-ships`  
- `!naval (offships) (defships)` - Naval sim  
  - Options: `-b` (blitzkrieg), `-f` (fortified)  
- `!spy (offspies) (defspies) (level)` - Spy sim  
  - Levels: 1 (Quick/Dirty), 2 (Normal), 3 (Extreme)  
  - Options: `-covert`, `-arcane`, `-tactician`, `-sn` (surveillance network), `-intel`, `-spies`, `-terrorize`, `-soldiers`, `-tanks`, `-planes`, `-ships`, `-missiles`, `-nukes`  

### War Management
- `!register [id]` - Start monitoring nation  
- `!unregister` - Stop monitoring  
- `!minreqs (mintanks) (minplanes) (minships) (mininfra)` - Set ping requirements  
- `!registered` - List monitored nations  
- `!beigemonitor [add/remove] [id]` - Monitor beige status  
- `!beigemonitored` - List monitored beige nations  

### War Channels
- `!war [targetid] [ping1]...[ping8]` - Create war channel  
- `!addwar [targetid]` - View active wars  
- `!updateall` - Update all war channels  
- `!add [ping1] (nationid)` - Add to war channel  
- `!leave` - Leave war channel  
- `!close` - Delete war channel (gov only)  

### Admin Commands
- `!quit` - Shutdown bot (owner only)  
- `!purge [limit]` - Purge messages (owner only)  
- `!ratio [channelid] [messageid]` - Ratio a message (owner only)  
- `!speak [channelid] [message]` - Send message as bot (owner only)  
- `!leaveserver [serverid]` - Leave server (owner only)  

## Installation & Setup
1. Clone this repository
2. Install dependencies: `pip install -r requirements.txt`
3. Configure `.env` and `config.py` with your API keys and Discord tokens
4. Run: `python warbot-suite.py`
