#testing firebase assess
#import firebase_admin
#from firebase_admin import credentials, db

#cred = credentials.Certificate("project-4--zero-responders-firebase-adminsdk-fbsvc-bf75074df3.json")
#firebase_admin.initialize_app(cred, {"databaseURL": "https://project-4--zero-responders-default-rtdb.europe-west1.firebasedatabase.app/"})

#db.reference("test").set({"hallo": "jij"})
#print(db.reference("test").get())

from datetime import datetime
import time

try:
    from zoneinfo import ZoneInfo
    TIJDZONE = ZoneInfo("Europe/Amsterdam")
except Exception:
    TIJDZONE = None

#game settings
minuut_lengte = 60
duration = 30
honger_per_min = 0.5
warmte_per_min = 0.5
trui_min_warmte = 5
storm_start = 12
storm_duration = 3
campfire_duration = 5
campfire_heat = 1
appel_effect_hunger = 1
grilled_fish_effect_hunger = 4
campfire_wood_price = 4
tent_wood_price = 6
tent_tarp_price = 1

#log function
def log_actions(game, player, action, item=None, amount=None, receiver=None, code=None):
    game["log"].append({
        "tijd": datetime.now(TIJDZONE).strftime("%H:%M:%S"),
        "minuut": game["minuut"],
        "speler": player,
        "actie": action,
        "item": item,
        "aantal": amount,
        "ontvanger": receiver,
        "code": code
        })

#players
def new_player(naam):
    return {
        "naam": naam,
        "status": "levend",
        "levens": 10,
        "honger": 6,
        "warmte": 6,
        "trui": False,
        "in_tent": False,
        "inventaris": {"hout": 0, "appels": 0, "rauwe vis": 0, "gegrilde vis": 0, "zeil": 0}
        }


#floor and ceiling
def floor_ceiling(number):
    return max(0, min(10, number))

#Game settings
def new_game(names):
    return {
        "minuut": 0,
        "storm_actief": False,
        "kampvuur_minuten": 0,
        "gezamelijke_opslag": {"hout": 0, "appels": 0, "rauwe vis": 0, "gegrilde vis": 0, "zeil": 0, "trui": 0},
        "tenten": [],
        "loopt": False,       
        "afgelopen": False,   
        "starttijd": None,     
        "pauze_op": None,     
        "storm_eind": None,   
        "spelers": {name: new_player(name) for name in names},
        "log":[],
        "status_log": [],
        "codes": make_codes()
        }

CODE_GROEPEN = [
    ("hout", 5, ["71284617310", "Spiegelbeeld", "Recordhouder", "BMFADW"]),
    ("rauwe vis", 4, ["SENTEOCVJW"]),
    ("rauwe vis", 2, ["35"]),
    ("appels", 4, ["Het is gelukt!"]),
    ("hout", 4, ["1"]),
    ("hout", 2, ["069202", "Emma Stone", "Danny Vera", "Glooien", "8", "Pizza", "Jetten", "Mis", "Postzegel", "Maandag", "29", "Piet piraat", "Witte walvis", "Constantinopel", "Parlement"]),
    ("appels", 2, [
    "570882", "Veenendaal", "Gladiool", "Wijzer", "Najib Amhali", "Rome", "Oranje",
    "Maria", "Mes", "Munt", "19", "Rivier", "Tafel", "Canberra", "Led Zeppelin"
]),
    ("rauwe vis", 1, [
    "Het uur van de wolf", "01877", "30", "Sleutel", "Vuur", "Wombat", "George Orwell",
    "Aurora", "Carrie Fisher", "1953"
]),
    ("zeil", 1, ["A8Ginevra", "C4Bonnie", "Lekkerbekje", "Whoo opgelost"]),
    ("appels", 1, [
    "Pieterburen", "Nederland in beweging", "16346", "1777", "Toon Hermans", "Punt",
    "Schep", "Bepaling", "Bril", "1100", "Madelief", "30371", "Dingetje", "1196",
    "336379", "Dienst", "Glijbaan", "Tilburg", "1109", "1228", "Sesamstraat", "Narcis",
    "Geschiedenis", "27 dagen", "Huid", "Kreeft", "Woody", "Lady Gaga", "Adele",
    "Game of Thrones", "Andre Rieu", "ABBA", "12", "Grogu", "Kadaver"
]),
    ("hout", 1, [
    "Werk", "Eentalig", "Frans Bauer", "Echte meisjes in de jungle", "1119",
    "Flemming", "Lang leve de liefde", "Tweevoud", "Marco van Basten",
    "Tussen kunst en kitsch", "Johan Cruijff", "Boek", "Grap", "Selena Gomez", "21400",
    "Iris", "Iconisch", "landkaart", "kaart", "Zeven", "Schaduw", "50", "Wit",
    "Daniel Craig", "Guinness", "Minecraft", "24", "Gotham City", "Better Call Saul",
    "Nijl", "World Wide Web", "The Godfather", "Canada", "Mufasa", "Corona",
    "Gouden Kalf"
])
    ]

def make_codes():
    codes = {}
    for item, aantal, lijst in CODE_GROEPEN:
        for code in lijst:
            codes[code] = {"item": item, "aantal": aantal, "gebruikt": False, "door": None, "minute": None}
    return codes

def start_storm(game):
    game["storm_actief"] = True
    game["kampvuur_minuten"] = 0
    game["storm_eind"] = game["minuut"] + storm_duration
    log_actions(game, "begeleider", "storm begint")
    return "De storm is begonnen."

#minute for player
def minute_passed(player, game):
    if player["status"] == "dood":
        return player
    
    #new hunger
    new_hunger = player["honger"] - honger_per_min
    player["honger"] = floor_ceiling(new_hunger)
    
    #new warmth
    if player["in_tent"]:
        loss = 0
    elif game["storm_actief"]:
        loss = 2 * warmte_per_min
    else:
        loss = warmte_per_min
    
    new_warmth = player["warmte"] - loss
    if game["kampvuur_minuten"] > 0:
        new_warmth += campfire_heat
    new_warmth = floor_ceiling(new_warmth)
    if player["trui"]:
        new_warmth = max(trui_min_warmte, new_warmth)
    player["warmte"] = new_warmth
    
    #new lives
    if player["honger"] == 0:
        player["levens"] = floor_ceiling(player["levens"] - 1)
    if player["warmte"] == 0:
        player["levens"] = floor_ceiling(player["levens"] - 1)
    
    #death
    if player["levens"] == 0:
        player["status"] = "dood"
        for item, amount in player["inventaris"].items():
            game["gezamelijke_opslag"][item] += amount
            player["inventaris"][item] = 0
        if player["trui"]:
            game["gezamelijke_opslag"]["trui"] += 1
            player["trui"] = False
        log_actions(game, player["naam"], "sterft")
  
    return player

#minute in game
def game_minute_passed(game):
    game["minuut"] += 1
    
    #storm on and off
    if game["minuut"] == storm_start and not game["storm_actief"]:
        start_storm(game)
    if game["storm_actief"] and game["minuut"] >= game["storm_eind"]:
        game["storm_actief"] = False
        log_actions(game, "begeleider", "storm voorbij")
    
    #minute pass for player
    for player in game["spelers"].values():
        minute_passed(player, game)
    
    #status log
    for name, player in game["spelers"].items():
        game["status_log"].append({
            "minuut": game["minuut"],
            "speler": name,
            "status": player["status"],
            "levens": player["levens"],
            "honger": player["honger"],
            "warmte": player["warmte"],
            "trui": player["trui"],
            "in_tent": player["in_tent"]
            })
    
    #campfire countdown
    if game["kampvuur_minuten"] > 0:
        game["kampvuur_minuten"] -= 1
    
    return game

def start_game(game):
    if game["starttijd"] is not None:
        return "Het spel is al gestart."
    game["loopt"] = True
    game["starttijd"] = time.time()
    log_actions(game, "begeleider", "spel start")
    return "Het spel is gestart!"


def pause_game(game):
    if not game["loopt"]:
        return "Het spel loopt niet."
    game["loopt"] = False
    game["pauze_op"] = time.time()
    log_actions(game, "begeleider", "pauze")
    return "Het spel is gepauzeerd."


def resume_game(game):
    if game["loopt"] or game["pauze_op"] is None:
        return "Het spel is niet gepauzeerd."
    game["starttijd"] += time.time() - game["pauze_op"]   # pause time doesn't count
    game["pauze_op"] = None
    game["loopt"] = True
    log_actions(game, "begeleider", "hervat")
    return "Het spel loopt weer."


def target_minute(game):
    """Which minute should the game be at now, based on the clock?"""
    if not game["loopt"]:
        return game["minuut"]
    verstreken = time.time() - game["starttijd"]
    return min(duration, int(verstreken // minuut_lengte))


def klok_tik(game):
    """Catches the game up to the right minute."""
    while game["minuut"] < target_minute(game):
        game_minute_passed(game)
    if game["minuut"] >= duration and game["loopt"]:
        game["loopt"] = False
        game["afgelopen"] = True
        log_actions(game, "begeleider", "spel afgelopen")
    return "tik"

#consume apple
def eat_apple(game, name):
    player = game["spelers"][name]
    
    #check if the player can consume
    if player["status"] == "dood":
        return "Je bent dood en kan niet meer eten."
    if player["inventaris"]["appels"] < 1:
        return "Je hebt geen appels."
    
    #consume
    player["inventaris"]["appels"] -= 1
    player["honger"] = floor_ceiling(player["honger"] + appel_effect_hunger)
    log_actions(game, name, "eet appel", "appels", 1)
    return "Je hebt een appel gegeten en je honger is 1 omhoog gegaan!"

#consume grilled fish
def eat_fish(game, name):
    player = game["spelers"][name]
    
    #check if the player can consume
    if player["status"] == "dood":
        return "Je bent dood en kan niet meer eten."
    if player["inventaris"]["gegrilde vis"] < 1:
        return "Je hebt geen gegrilde vis."
    
    #consume
    player["inventaris"]["gegrilde vis"] -= 1
    player["honger"] = floor_ceiling(player["honger"] + grilled_fish_effect_hunger)
    log_actions(game, name, "eet gegrilde vis", "gegrilde vis", 1)
    return "Je hebt gegrilde vis gegeten en je honger is 4 omhoog gegaan!"

#donate inventory items to other players
def donate(game, giver, receiver, item, amount):
    player_giver = game["spelers"][giver]
    player_receiver = game["spelers"][receiver]
    
    #check if the player can donate
    if player_giver["status"] == "dood":
        return "Je bent dood en kan niet meer doneren."
    if player_receiver["status"] == "dood":
        return "De persoon aan wie je wil doneren is dood, het is niet mogelijk om aan deze persoon te doneren."
    if giver == receiver:
        return "Je kan niet aan jezelf doneren."
    if player_giver["inventaris"][item] < amount:
        return "Je hebt niet genoeg om te doneren, check je inventaris."

    #donation
    player_receiver["inventaris"][item] += amount
    player_giver["inventaris"][item] -= amount
    log_actions(game, giver, "doneert", item, amount, receiver)
    return (f"Je hebt {amount} van {item} gedoneerd aan {receiver}, jouw eigen voorraad is met {amount} omlaag gegaan.")

#donate inventory items to shared storage
def put_in_storage(game, name, item, amount):
    player = game["spelers"][name]
    
    #check if the player can donate
    if player["status"] == "dood":
        return "Je bent dood en kan niet meer doneren."
    if player["inventaris"][item] < amount:
        return "Je hebt niet genoeg om te doneren, check je inventaris."

    #donation
    game["gezamelijke_opslag"][item] += amount
    player["inventaris"][item] -= amount
    log_actions(game, name, "in opslag", item, amount)
    return (f"Je hebt {amount} van {item} gedoneerd aan de gezamelijke opslag, jouw eigen voorraad is met {amount} omlaag gegaan.")

#take item form storage
def take_from_storage(game, name, item, amount):
    player = game["spelers"][name]
    
    if player["status"] == "dood":
        return "Je bent dood en kan geen acties meer uitvoeren."
    
    #check if there are enough items in the storage
    if game["gezamelijke_opslag"][item] < amount:
        return (f"Er is niet genoeg {item} beschikbaar, check de gezamelijke opslag.")
    
    #transfer items from shared storage to players inventory
    player["inventaris"][item] += amount
    game["gezamelijke_opslag"][item] -= amount
    log_actions(game, name, "uit opslag", item, amount)
    return (f"Er is {amount} {item} uit de gezamelijke opslag gehaald en bijgevoegd aan je inventaris.")


#building a campfire
def build_campfire(game, name):
    player = game["spelers"][name]
    
    #Check requirements for building
    if player["status"] == "dood":
        return "Je bent dood en kan geen acties meer uitvoeren."
    if game["gezamelijke_opslag"]["hout"] < campfire_wood_price:
        return ("Er is niet genoeg hout beschikbaar om een kampvuur te maken, check de gezamelijke opslag.")

    #building campfire
    game["kampvuur_minuten"] += campfire_duration
    game["gezamelijke_opslag"]["hout"] -= campfire_wood_price
    log_actions(game, name, "bouwt kampvuur", "hout", campfire_wood_price)
    return f"Je hebt een kampvuur gemaakt! Het kampvuur brandt nog {game["kampvuur_minuten"]} minuten."

#grilling fish
def grill_fish(game, name):
    player = game["spelers"][name]
    
    #check if player has all requirements to grill fish
    if player["status"] == "dood":
        return "Je bent dood en kan geen acties meer uitvoeren."
    if player["inventaris"]["rauwe vis"] < 1:
        return "Je hebt niet genoeg rauwe vis om te grillen."
    if game["kampvuur_minuten"] <=0:
        return "Er is geen kampvuur om op te grillen, maak eerst een kampvuur."
    
    #grill fish
    player["inventaris"]["gegrilde vis"] += 1
    player["inventaris"]["rauwe vis"] -= 1
    log_actions(game, name, "grilt vis", "rauwe vis", 1)
    return "Je hebt een vis gegrild!"
    
#building a tent
def build_tent(game, name, user1, user2):
    player = game["spelers"][name]
    user_1 = game["spelers"][user1]
    user_2 = game["spelers"][user2]
    
    #check if tent requirements are made
    if player["status"] == "dood":
        return "Je bent dood en kan geen acties meer uitvoeren."
    if user_1["status"] == "dood" or user_2["status"] == "dood":
        return "Niet alle speler die je hebt gekozen zijn levend, zoek levende spelers die in de tent kunnen verblijven."
    if user1 == user2:
        return "Je hebt twee keer dezelfde speler ingevoerd, vul twee verschillende spelers in."
    if user_1["in_tent"] == True or user_2["in_tent"] == True:
        return "Een van de spelers die je hebt gekozen zit al in een tent, kies een speler die nog niet in een tent zit."
    if game["gezamelijke_opslag"]["hout"] < tent_wood_price or game["gezamelijke_opslag"]["zeil"] < tent_tarp_price:
        return ("Er is niet genoeg hout of zeil beschikbaar om een tent te maken, check de gezamelijke opslag.")

    #built tent
    game["tenten"].append([user1, user2])
    user_1["in_tent"] = True
    user_2["in_tent"] = True
    
    game["gezamelijke_opslag"]["hout"] -= tent_wood_price
    game["gezamelijke_opslag"]["zeil"] -= tent_tarp_price
    log_actions(game, name, "bouwt tent", receiver = f"{user1} en {user2}")
    return f"Je hebt een tent gebouwd voor {user1} en {user2}."
    
#put sweater on and off
def put_on_sweater(game, name):
    player = game["spelers"][name]
    
    if player["status"] == "dood":
        return "Je bent dood en kan geen acties meer uitvoeren."
    if player["trui"] == True:
        return "You are already wearing a sweater."
    if game["gezamelijke_opslag"]["trui"] < 1:
        return "Er is geen trui in de gezamelijke opslag."
    
    #putting on the sweater
    player["trui"] = True
    game["gezamelijke_opslag"]["trui"] -= 1
    log_actions(game, name, "trekt trui aan", "trui", 1)
    return "Je hebt een trui aangetrokken."
    
def put_off_sweater(game, name):
    player = game["spelers"][name]
    if not player["trui"]:
        return "Je hebt geen trui aan."
    
    #putting on the sweater
    player["trui"] == False
    game["gezamelijke_opslag"]["trui"] += 1
    log_actions(game, name, "trekt trui uit", "trui", 1)
    return "Je hebt je trui uitgetrokken en in de gezamelijke opslag gelegd."
        

#!!!!!!!!!!!!!! Create CODES
#if code not in game["codes"]:
    #game["codes"][code] = {"item": item, "aantal": amount_per_code, "gebruikt": False, "door": None, "minute": None}




#enter reward code
def redeem_code(game, name, code):
    player = game["spelers"][name]
    
    if player["status"] == "dood":
        return "Je bent dood en kan geen acties meer uitvoeren."
    
    code_entered = code.strip().lower()
    found = None
    for c in game["codes"]:
        if c.lower() == code_entered:
            found = c
    
    if found is None:
        return "Deze code bestaat niet. Controleer de spelling."
    
    info = game["codes"][found]
    if info["gebruikt"]:
        return "Deze code is al opgebruikt."
    
    item = info["item"]
    amount = info["aantal"]
    player["inventaris"][item] += amount
    info["gebruikt"] = True
    info["door"] = name
    info["minuut"] = game["minuut"]
    
    log_actions(game, name, "code verzilvert", item, amount, code=found)
    return (f"De code is verzilverd, {amount} {item} is toegevoegd aan je inventaris.")



#testrun
