#testing firebase assess
#import firebase_admin
#from firebase_admin import credentials, db

#cred = credentials.Certificate("project-4--zero-responders-firebase-adminsdk-fbsvc-bf75074df3.json")
#firebase_admin.initialize_app(cred, {"databaseURL": "https://project-4--zero-responders-default-rtdb.europe-west1.firebasedatabase.app/"})

#db.reference("test").set({"hallo": "jij"})
#print(db.reference("test").get())

from datetime import datetime

#game settings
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
def log_actions(game, player, action, item=None, amount=None, receiver=None):
    game["log"].append({
        "tijd": datetime.now().strftime("%H:%M:%S"),
        "minuut": game["minuut"],
        "speler": player,
        "actie": action,
        "item": item,
        "aantal": amount,
        "ontvanger": receiver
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
        "spelers": {name: new_player(name) for name in names},
        "log":[],
        "status_log": [],
        "codes": {"Pieterburen": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Nederland in beweging": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Werk": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "16346": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Eentalig": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "1777": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Toon Hermans": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "570882": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Frans Bauer": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Punt": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Schep": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Echte meisjes in de jungle": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Bepaling": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "1119": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Flemming": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Bril": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "069202": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Lang leve de liefde": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Tweevoud": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Veenendaal":{"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None} ,
                  "1100": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Madelief": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Marco van Basten": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "30371": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Tussen kunst en kitsch": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Dingetje": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Johan Cruijff": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "1196": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Emma Stone": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Boek": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "336379": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Grap": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Gladiool": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Selena Gomez": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Dienst": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "21400": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Wijzer": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Het uur van de wolf": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Glijbaan": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Tilburg": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Najib Amhali": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "1109": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Iris": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Danny Vera":{"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None} ,
                  "1228": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Iconisch": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Glooien": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Sesamstraat": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "01877": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Narcis": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Rome": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "8": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Oranje": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "30": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Pizza": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Sleutel": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Maria": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Jetten": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Mes": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None},
                  "Mis": {"item": None, "aantal": None, "gebruikt": False, "door": None, "minute": None}
                  }
        }

#{"item": item, "aantal": amount_per_code, "gebruikt": False, "door": None, "minute": None}

#minute for player
def minute_passed(player, game):
    if player["status"] == "dood":
        return player
    
    #new hunger
    new_hunger = player["honger"] - honger_per_min
    player["honger"] = floor_ceiling(new_hunger)
    
    #new warmth
    loss = warmte_per_min
    new_warmth = player["warmte"]
    
    if game["storm_actief"] == True:
        loss = 2 * loss
    else:
        loss = warmte_per_min
    
    if player["trui"] == True:
        new_warmth = player["warmte"] - loss
        player["warmte"] = max(trui_min_warmte, min(10, new_warmth))
    if player["in_tent"] == True:
        loss = 0
    else:
        new_warmth = player["warmte"] - loss
        player["warmte"] =floor_ceiling(new_warmth)
    if game["kampvuur_minuten"] > 0:
        new_warmth += campfire_heat
        player["warmte"] = floor_ceiling(new_warmth)
    
    #new lives
    if player["honger"] == 0:
        new_lives = player["levens"] - 1
        player["levens"] = floor_ceiling(new_lives)
    if player["warmte"] == 0:
        new_lives = player["levens"] - 1
        player["levens"] = floor_ceiling(new_lives)
    if player["levens"] == 0:
        player["status"] = "dood"
        for item, amount in player["inventaris"].items():
            game["gezamelijke_opslag"][item] += amount
            player["inventaris"][item] = 0
        if player["trui"] == True:
            game["gezamelijke_opslag"]["trui"] += 1

    
    return player

#minute in game
def game_minute_passed(game):
    game["minuut"] += 1
    
    #storm on and off
    if game["minuut"] == storm_start:
        game["storm_actief"] = True
        game["kampvuur_minuten"] = 0
    if game["minuut"] == storm_start + storm_duration:
        game["storm_actief"] = False
    
    #minute pass for player
    for player in game["spelers"].values():
        minute_passed(player, game)
        
    #campfire countdown
    if game["kampvuur_minuten"] > 0:
        game["kampvuur_minuten"] -= 1
    
    return game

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
    log_actions(game, name, "eet appel", 1)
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
    log_actions(game, name, "eet gegrilde vis", 1)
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
    if player_giver == receiver:
        return "Je kan niet aan jezelf doneren."
    if player_giver["inventaris"][item] < amount:
        return "Je hebt niet genoeg om te doneren, check je inventaris."

    #donation
    player_receiver["inventaris"][item] += amount
    player_giver["inventaris"][item] -= amount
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


#grilling fish
def grill_fish(game, name):
    player = game["spelers"][name]
    
    #check if player has all requirements to grill fish
    if player["status"] == "dood":
        return "Je bent dood en kan geen acties meer uitvoeren."
    if player["inventaris"]["rauwe vis"] < 1:
        return "Je hebt niet genoeg rauwe vis om te grillen."
    
    #grill fish
    if game["kampvuur_minuten"] > 0:
        player["inventaris"]["gegrilde vis"] += 1
        player["inventaris"]["rauwe vis"] -= 1
    else:
        return "Er is geen kampvuur om op te grillen, maak eerst een kampvuur."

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
    if user_1 == user_2:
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
    
def put_off_sweater(game, name):
    player = game["spelers"][name]
    
    #putting on the sweater
    if player["trui"] == True:
        game["gezamelijke_opslag"]["trui"] += 1
        player["trui"] = False
    else:
        return "Je hebt geen trui aan."

#!!!!!!!!!!!!!! Create CODES
#if code not in game["codes"]:
    #game["codes"][code] = {"item": item, "aantal": amount_per_code, "gebruikt": False, "door": None, "minute": None}




#enter reward code
def redeem_code(game, name, code):
    player = game["spelers"][name]
    
    if player["status"] == "dood":
        return "Je bent dood en kan geen acties meer uitvoeren."
    if code in game["codes"]:
        if game["codes"][code]["gebruikt"] == True:
            return "Deze code is al opgebruikt."
        else:
            item = game["codes"][code]["item"]
            amount = game["codes"][code]["aantal"]
            player["inventaris"][item] += amount
            
            game["codes"][code]["gebruikt"] = True
            game["codes"][code]["door"] = name
            game["codes"][code]["minute"] = game["minuut"]
            
            return (f"De code is verzilverd, {amount} {item} is toegevoegd aan je inventaris.")
    else:
        return "Dit is niet de juist code."



#testrun
if __name__ == "__main__":
    # 1. Make a new game and save it
    game = new_game(["Anna", "Bram"])
    game["spelers"]["Anna"]["inventaris"]["appels"] = 3
    print("Saved:", save_game(game))

    # 2. Load it, perform an action, save again
    game = load_game()
    print(donate(game, "Anna", "Bram", "appels", 1))
    save_game(game)

    # 3. Load again and check
    game = load_game()
    print("Anna:", game["spelers"]["Anna"]["inventaris"])
    print("Bram:", game["spelers"]["Bram"]["inventaris"])
    print("Tents:", game["tenten"])