import streamlit as st
from firebase_code1 import *
st.caption("versie 2")

#couples the player to the right phone
rol = st.query_params.get("rol")
speler_naam = st.query_params.get("speler")

def klik_start():
    st.session_state["bericht"] = perform_action(start_game)

def klik_pauze():
    st.session_state["bericht"] = perform_action(pause_game)

def klik_hervat():
    st.session_state["bericht"] = perform_action(resume_game)

def klik_storm():
    st.session_state["bericht"] = perform_action(start_storm)

def klik_code():
    code = st.session_state["code_invoer"]
    st.session_state["bericht"] = perform_action(redeem_code, speler_naam, code)
    st.session_state["code_invoer"] = ""

def klik_gril_vis():
    st.session_state["bericht"] = perform_action(grill_fish, speler_naam)

def klik_eet_appel():
    st.session_state["bericht"] = perform_action(eat_apple, speler_naam)

def klik_eet_gegrildevis():
    st.session_state["bericht"] = perform_action(eat_fish, speler_naam)

def klik_trui_aan():
    st.session_state["bericht"] = perform_action(sweater_on, speler_naam)

def klik_trui_uit():
    st.session_state["bericht"] = perform_action(sweater_off, speler_naam)

def klik_in_opslag():
    item = st.session_state["in_item"]
    aantal = st.session_state["in_aantal"] 
    st.session_state["bericht"] = perform_action(put_in_storage, speler_naam, item, aantal)

def klik_uit_opslag():
    item = st.session_state["uit_item"]
    aantal = st.session_state["uit_aantal"] 
    st.session_state["bericht"] = perform_action(take_from_storage, speler_naam, item, aantal)

def klik_doneer():
    ontvanger = st.session_state["don_ontvanger"]
    item = st.session_state["don_item"]
    aantal = st.session_state["don_aantal"]
    st.session_state["bericht"] = perform_action(donate, speler_naam, ontvanger, item, aantal)

@st.fragment(run_every="5s")
def toon_begeleider():
    if "bericht" in st.session_state:
        st.toast(st.session_state.pop("bericht"))

    game = load_game()

    # the clock: catch up if the game is behind
    if game["loopt"] and (game["minuut"] < target_minute(game) or game["minuut"] >= duration):
        perform_action(klok_tik)
        game = load_game()

    st.title("Begeleiderspagina")

    if game["afgelopen"]:
        st.success("Het spel is afgelopen.")
    elif game["loopt"]:
        st.info(f"Het spel loopt: minuut {game['minuut']} van {duration}")
    elif game["starttijd"] is None:
        st.warning("Het spel is nog niet gestart.")
    else:
        st.warning(f"Gepauzeerd op minuut {game['minuut']}")

    if game["storm_actief"]:
        st.error("Storm actief!")
    st.write(f"Kampvuur: nog {game['kampvuur_minuten']} minuten")

    col1, col2, col3 = st.columns(3)
    col1.button("Start spel", on_click=klik_start, disabled=game["starttijd"] is not None)
    if game["loopt"]:
        col2.button("Pauzeer", on_click=klik_pauze)
    else:
        col2.button("Hervat", on_click=klik_hervat, disabled=game["pauze_op"] is None)
    col3.button("Start storm nu", on_click=klik_storm,
                disabled=game["storm_actief"] or not game["loopt"])

    st.subheader("Spelers")
    rijen = [{"speler": naam, "status": s["status"], "levens": s["levens"],
              "honger": s["honger"], "warmte": s["warmte"],
              "trui": s["trui"], "tent": s["in_tent"]}
             for naam, s in game["spelers"].items()]
    st.dataframe(rijen, hide_index=True)

    st.subheader("Gezamenlijke opslag")
    st.write(game["gezamelijke_opslag"])

#refresh every 3 seconds
@st.fragment(run_every="3s")
def toon_app():
    if "bericht" in st.session_state:
        st.toast(st.session_state.pop("bericht"))
    
    game = load_game()
    if speler_naam not in game["spelers"]:
        st.error(f"Speler {speler_naam} bestaat niet in dit spel.")
        return
    
    speler = game["spelers"][speler_naam]
    
    if game["afgelopen"]:
        st.success("Het spel is afgelopen. Bedankt voor het meedoen!")
        return
    if not game["loopt"]:
        if game["starttijd"] is None:
            st.info("Het spel is nog niet begonnen. Wacht op de begeleider.")
        else:
            st.warning("Het spel is gepauzeerd.")
        return
    
    tab_status, tab_inventaris, tab_opslag, tab_doneren = st.tabs(
        ["Status", "Inventaris", "Gezamelijke opslag", "Doneren"])
    
    with tab_status:
        st.title(f"Status van {speler_naam}")
        st.caption(f"Minuut {game['minuut']} van {duration}")
        if game["storm_actief"]:
            st.warning("Er woedt een storm! Je verliest sneller warmte en kampvuren zijn gedoofd.")
        st.metric("Levens", speler["levens"])
        st.progress(speler["honger"] / 10, text=f"Voedsel: {speler["honger"]} / 10")
        st.progress(speler["warmte"] / 10, text=f"Warmte: {speler["warmte"]} / 10")
        if speler["status"] == "dood":
            st.error("Je bent dood.")
        if speler["in_tent"] == True:
            st.write("Je zit in een tent.")
        if speler["trui"] == True:
            st.write("Je draagt een trui.")
            
    with tab_inventaris:
        st.subheader("Code invoeren")
        st.text_input("Code van de puzzel", key="code_invoer")
        st.button("Verzilver code", on_click=klik_code)
        st.divider()
        st.subheader("Mijn inventaris")
        for item, aantal in speler["inventaris"]. items():
            st.write(f"{item}: {aantal}")
        st.button("Gril rauwe vis", on_click=klik_gril_vis, disabled=speler["inventaris"]["rauwe vis"]<1)
        st.button("Eet een appel", on_click=klik_eet_appel, disabled=speler["inventaris"]["appels"]<1)
        st.button("Eet een gegrilde vis", on_click=klik_eet_gegrildevis, disabled=speler["inventaris"]["gegrilde vis"]<1)
        if speler["trui"] == True:
            st.write("Je draagt een trui.")
            st.button("Doe trui uit", on_click=klik_trui_uit)
        else:
            st.button("Doe trui aan", on_click=klik_trui_aan, disabled=game["gezamelijke_opslag"]["trui"]<1)
    
    with tab_opslag:
        st.subheader("Gezamelijke opslag")
        for item, aantal in game["gezamelijke_opslag"].items():
            st.write(f"{item}: {aantal}")
            
        st.divider()
        st.write("*Plaats iets in de opslag*")
        st.selectbox("Item", list(speler["inventaris"].keys()), key="in_item")
        st.number_input("Aantal", min_value=1, max_value=10, step=1, key="in_aantal")
        st.button("Plaats iets in de opslag", on_click=klik_in_opslag)
        
        st.write("*Iets uit de opslag pakken*")
        st.selectbox("Item", list(game["gezamelijke_opslag"].keys()), key="uit_item")
        st.number_input("Aantal", min_value=1, max_value=10, step=1, key="uit_aantal")
        st.button("Haal iets uit de opslag", on_click=klik_uit_opslag)
        
        
    with tab_doneren:
        st.subheader("Doneren aan andere spelers")
        ontvangers = [naam for naam, s in game["spelers"].items()
                      if s["status"] == "levend" and naam != speler_naam]
        
        if len(ontvangers) == 0:
            st.info("Er is niemand om aan te doneren.")
        else:
            st.selectbox("Aan wie?", ontvangers, key="don_ontvanger")
            st.selectbox("Wat?", list(speler["inventaris"].keys()), key="don_item")
            st.number_input("Hoeveel?", min_value=1, max_value=10, step=1, key="don_aantal")
            st.button("Doneer", on_click=klik_doneer)

if rol == "begeleider":
    toon_begeleider()
elif speler_naam is None:
    st.error("Geen speler gekozen, voeg ?speler=NAAM toe aan de link.")
else:
    toon_app()