import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv('TOKEN')
EMAIL = os.getenv('EMAIL')
PASSWORD = os.getenv('PASSWORD')
V3_API_KEY = os.getenv('V3_API_KEY')
API_KEY = os.getenv('API_KEY')
API_KEYS = os.getenv('API_KEYS').split(',')
OBLIVION_KEY = API_KEYS[0]
ALLIANCES = os.getenv('ALLIANCES').split(',')
leadership_role_name = os.getenv('leadership_role_name')
milcom_role_name = os.getenv('milcom_role_name')
membership_role_names = os.getenv('membership_role_names').split(',')
names_ob = os.getenv('names_ob').split(',')
ids_ob = [int(id) for id in os.getenv('ids_ob').split(',')]
pings_ob = os.getenv('pings_ob').split(',')
monitor_alliance_ids = [int(id) for id in os.getenv('monitor_alliance_ids').split(',')]
war_category_id = int(os.getenv('war_category_id'))
alert_channel_id = int(os.getenv('alert_channel_id'))
private_alert_channel_id = int(os.getenv('private_alert_channel_id'))
trade_alert_channel_id = int(os.getenv('trade_alert_channel_id'))
war_alert_channel_id = int(os.getenv('war_alert_channel_id'))
alliance_alert_channel_id = int(os.getenv('alliance_alert_channel_id'))
alliance_war_monitor_channel_id = int(os.getenv('alliance_war_monitor_channel_id'))
alliance_rss_monitor_channel_id = int(os.getenv('alliance_rss_monitor_channel_id'))
alliance_color_monitor_channel_id = int(os.getenv('alliance_color_monitor_channel_id'))
alliance_bank_monitor_channel_id = int(os.getenv('alliance_bank_monitor_channel_id'))
error_channel_id = int(os.getenv('error_channel_id'))
my_ping_id = int(os.getenv('my_ping_id'))
local_tz = 'US/Eastern'
