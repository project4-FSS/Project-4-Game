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
    game.setdefault("loopt", False)
    game.setdefault("afgelopen", False)
    game.setdefault("starttijd", None)
    game.setdefault("pauze_op", None)
    game.setdefault("storm_eind", None)
    
    for code in game["codes"].values():
        game.setdefault("door", None)
        game.setdefault("minuut", None)
    
    return game

def load_game():
    r = requests.get(f"{URL}/spel.json", params={"auth": SECRET})
    if r.status_code != 200:
        raise Exception(f"Firebase fout {r.status_code}: {r.text}")
    game = r.json()
    if game is None:
        return None
   
    return repair_game(game)

def load_game_version():
    r = requests.get(f"{URL}/spel.json", params={"auth": SECRET}, headers={"X-Firebase-ETag": "true"})
    version = r.headers["ETag"]
    game = repair_game(r.json())
    return game, version

def save_rows(new_rows):
    for path, rows in new_rows.items():
        for row in rows:
            requests.post(f"{URL}/{path}.json", params={"auth": SECRET}, json=row)

def load_rows(path):
    r = requests.get(f"{URL}/{path}.json", params={"auth": SECRET})
    data = r.json()
    if data is None:
        return []
    return [data[key] for key in sorted(data)]

def save_game_if_unchanged(game, version):
    r = requests.put(f"{URL}/spel.json", params={"auth": SECRET}, json=game, headers={"if-match": version})
    return r.status_code

def perform_action(action, *arg):
    for attempt in range(5):
        game, version = load_game_version()
        message = action(game, *arg)
        
        new_rows = {"log": game["log"], "status_log": game["status_log"]}
        game["log"] = []
        game["status_log"] = []
        
        status = save_game_if_unchanged(game, version)
        if status == 200:
            save_rows(new_rows)
            return message
        else:
            return "Iemand anders was helaas sneller, probeer het nog een keer."

#testrun
