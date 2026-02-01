import asyncio, aiohttp

_last_query_time = 0
rate_limit = 0.1

queryList = {
    'alliances': '''query getAlliances {{
        alliances({0}) {{
            data {{
                bankrecs(stype: 2, rtype: 2) {{
                    aluminum
                    banker {{
                        alliance {{
                            id
                            name
                        }}
                        id
                        nation_name
                    }}
                    bauxite
                    coal
                    date
                    food
                    gasoline
                    iron
                    lead
                    money
                    munitions
                    note
                    oil
                    receiver_id
                    steel
                    uranium
                }}
                id
                name
                nations(alliance_position: [2, 3, 4, 5], vmode: false) {{
                    alliance {{
                        name
                    }}
                    color
                    espionage_available
                    food
                    id
                    last_active
                    leader_name
                    nation_name
                    score
                    spies
                    spy_satellite
                    uranium
                    war_policy
                }}
                wars(active: true) {{
                    att_points
                    att_resistance
                    attacker {{
                        aircraft
                        alliance {{
                            id
                            name
                        }}
                        id
                        nation_name
                        ships
                        soldiers
                        spies
                        tanks
                    }}
                    def_points
                    def_resistance
                    defender {{
                        aircraft
                        alliance {{
                            id
                            name
                        }}
                        id
                        nation_name
                        ships
                        soldiers
                        spies
                        tanks
                    }}
                }}
            }}
            paginatorInfo {{
                hasMorePages
            }}
        }}
    }}''',
    'bankrecs': '''query getBankrecs {{
        bankrecs({0}) {{
            data {{
                aluminum
                banker {{
                    alliance {{
                        id
                        name
                    }}
                    id
                    nation_name
                }}
                bauxite
                coal
                date
                food
                gasoline
                iron
                lead
                money
                munitions
                note
                oil
                receiver_type
                receiver {{
                    advanced_pirate_economy
                    id
                    leader_name
                    nation_name
                    pirate_economy
                    war_policy
                }}
                sender_type
                sender {{
                    advanced_pirate_economy
                    id
                    leader_name
                    nation_name
                    pirate_economy
                    war_policy
                }}
                steel
                uranium
            }}
            paginatorInfo {{
                hasMorePages
            }}
        }}
    }}''',
    'me': '''query getAPIKey {{
        me {{
            requests
            max_requests
        }}
    }}''',
    'nations': '''query getNations {{
        nations({0}) {{
            data {{
                activity_center
                advanced_engineering_corps
                advanced_pirate_economy
                advanced_urban_planning
                aircraft
                alliance {{
                    name
                }}
                alliance_position
                arable_land_agency
                arms_stockpile
                bauxite_works
                beige_turns
                bureau_of_domestic_affairs
                center_for_civil_engineering
                central_intelligence_agency
                cities {{
                    barracks
                    drydock
                    factory
                    hangar
                    infrastructure
                    land
                }}
                clinical_research_center
                color
                date
                defensive_wars_count
                emergency_gasoline_reserve
                espionage_available
                fallout_shelter
                government_support_agency
                green_technologies
                guiding_satellite
                id
                international_trade_center
                iron_dome
                iron_works
                last_active
                leader_name
                mars_landing
                mass_irrigation
                metropolitan_planning
                military_doctrine
                military_research_center
                military_salvage
                missile_launch_pad
                missiles
                moon_landing
                nation_name
                nuclear_launch_facility
                nuclear_research_facility
                nukes
                num_cities
                offensive_wars_count
                pirate_economy
                population
                projects
                project_bits
                propaganda_bureau
                recycling_initiative
                research_and_development_center
                score
                ships
                soldiers
                space_program
                specialized_police_training_program
                spies
                spy_attacks
                spy_satellite
                surveillance_network
                tanks
                telecommunications_satellite
                uranium_enrichment_program
                urban_planning
                vacation_mode_turns
                vital_defense_system
                war_policy
                wars(active: true) {{
                    att_id
                    att_points
                    att_resistance
                    attacker {{
                        nation_name
                    }}
                    def_id
                    def_points
                    def_resistance
                    defender {{
                        nation_name
                    }}
                    id
                }}
            }}
            paginatorInfo {{
                hasMorePages
            }}
        }}
    }}''',
    'top_trade_info': '''query getTopTrades {{
        top_trade_info {{
            resources {{
                resource
                best_buy_offer {{
                    price
                }}
                best_sell_offer {{
                    price
                }}
            }}
        }}
    }}''',
    'trades': '''query getTrades {{
        trades(first: 50, accepted: true, orderBy: {{column: DATE_ACCEPTED, order: DESC}}) {{
            data {{
                buy_or_sell
                sender_id
                sender {{
                    nation_name
                    alliance {{
                        name
                    }}
                }}
                receiver {{
                    nation_name
                    alliance {{
                        name
                    }}
                }}
                receiver_id
                offer_resource
                offer_amount
                price
            }}
            paginatorInfo {{
                hasMorePages
            }}
        }}
    }}''',
    'wars': '''query getWars {{
        wars({0}) {{
            data {{
                att_alliance_id
                att_alliance_position
                att_id
                att_points
                att_resistance
                attacker {{
                    advanced_pirate_economy
                    aircraft
                    alliance {{
                        name
                    }}
                    defensive_wars_count
                    id
                    leader_name
                    missiles
                    nation_name
                    nukes
                    num_cities
                    offensive_wars_count
                    pirate_economy
                    score
                    ships
                    soldiers
                    spies
                    tanks
                }}
                attacks {{
                    aluminum_looted
                    att_id
                    bauxite_looted
                    coal_looted
                    def_id
                    food_looted
                    gasoline_looted
                    iron_looted
                    lead_looted
                    loot_info
                    money_looted
                    munitions_looted
                    oil_looted
                    steel_looted
                    type
                    uranium_looted
                }}
                date
                def_alliance_id
                def_alliance_position
                def_id
                def_points
                def_resistance
                defender {{
                    advanced_pirate_economy
                    aircraft
                    alliance {{
                        name
                    }}
                    defensive_wars_count
                    id
                    leader_name
                    missiles
                    nation_name
                    nukes
                    num_cities
                    offensive_wars_count
                    pirate_economy
                    score
                    ships
                    soldiers
                    spies
                    tanks
                }}
                id
                turns_left
                war_type
                winner_id
            }}
            paginatorInfo {{
                hasMorePages
            }}
        }}
    }}'''
}

# 0 = successful
# 1 = not a valid query/blank query
async def process_return_value(queryType, return_json):
    if queryType == 'top_trade_info':
        return return_json['data'][queryType]['resources'], 0, False
    elif queryType == 'me':
        return return_json['data'][queryType], 0, False
    elif 'data' in return_json and 'data' in return_json['data'][queryType]:
        return return_json['data'][queryType]['data'], 0, return_json['data'][queryType]['paginatorInfo']['hasMorePages']
    else:
        return None, 1, False

async def execute_query(queryType, args, api_key, max_retries=3, timeout=60):
    global _last_query_time
    retry_count = 0
    last_error = None
    while retry_count < max_retries:
        try:
            elapsed = asyncio.get_event_loop().time() - _last_query_time
            if elapsed < rate_limit:
                await asyncio.sleep(rate_limit - elapsed)
            _last_query_time = asyncio.get_event_loop().time()
            query = queryList[queryType].format(args)
            payload = {"query": query}
            timeout_obj = aiohttp.ClientTimeout(total=timeout)
            async with aiohttp.request(
                'POST', 
                'https://api.politicsandwar.com/graphql?api_key=' + api_key,
                json=payload,
                timeout=timeout_obj
            ) as r:
                if r.status == 200:
                    return_json = await r.json()
                    return await process_return_value(queryType, return_json)
                else:
                    # 2 = page loading failed
                    last_error = (None, 2, False)
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            print(e)
            if isinstance(e, aiohttp.ServerDisconnectedError):
                last_error = (None, 3, False)  # 3 = server disconnected
            elif isinstance(e, aiohttp.ClientPayloadError):
                last_error = (None, 4, False)  # 4 = payload error
            elif isinstance(e, asyncio.TimeoutError):
                last_error = (None, 5, False)  # 5 = timeout
            else:
                last_error = (None, 6, False)  # 6 = other client error
            # Exponential backoff before retry
            await asyncio.sleep(min(2 ** retry_count, 10))
        retry_count += 1
    return last_error
