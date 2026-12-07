import requests
from python_code import *

try:
    import streamlit as st
    URL = st.secrets["URL"]
    SECRET = st.secrets["SECRET"]
except Exception:
    from secret import URL, SECRET

def save_game(game):
    r = requests.put(f"{URL}/spel.json", params={"auth": SECRET}, json=game)
    return r.status_code == 200

def repair_game(game):
    game.setdefault("tenten", [])
    game.setdefault("codes", {})
    game.setdefault("log", [])
    game.setdefault("status_log", [])
    
    for code in game["codes"].values():
        game.setdefault("door", None)
        game.setdefault("minuut", None)
    
    return game

def load_game():
    r = requests.get(f"{URL}/spel.json", params={"auth": SECRET})
    game = r.json()
    if game is None:
        return None
   
    return repair_game(game)

def load_game_version():
    r = requests.get(f"{URL}/spel.json", params={"auth": SECRET}, headers={"X-Firebase-ETag": "true"})
    version = r.headers["ETag"]
    game = repair_game(r.json())
    return game, version

def save_game_if_unchanged(game, version):
    r = requests.put(f"{URL}/spel.json", params={"auth": SECRET}, json=game, headers={"if-match": version})
    return r.status_code

def perform_action(action, *arg):
    for attempt in range(5):
        game, version = load_game_version()
        message = action(game, *arg)
        status = save_game_if_unchanged(game, version)
        if status == 200:
            return message
        else:
            return "Iemand anders was helaas sneller, probeer het nog een keer."

#testrun
if __name__ == "__main__":
    # Start a fresh game
    game = new_game(["Anna", "Bram"])
    game["gezamelijke_opslag"]["hout"] = 4
    save_game(game)

    # Two "phones" fetch the game at the same time
    game_anna, version_anna = load_game_version()
    game_bram, version_bram = load_game_version()

    print(take_from_storage(game_anna, "Anna", "hout", 4))
    print(take_from_storage(game_bram, "Bram", "hout", 4))

    print("Anna saves:", save_game_if_unchanged(game_anna, version_anna))   # 200
    print("Bram saves:", save_game_if_unchanged(game_bram, version_bram))   # 412!

    # Now the safe way
    print(perform_action(take_from_storage, "Bram", "hout", 4))   # not enough wood

    game = load_game()
    print("Storage:", game["gezamelijke_opslag"]["hout"])                  # 0
    print("Anna:", game["spelers"]["Anna"]["inventaris"]["hout"])          # 4
    print("Bram:", game["spelers"]["Bram"]["inventaris"]["hout"])          # 0