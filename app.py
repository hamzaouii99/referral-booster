import os, sqlite3, datetime, requests, streamlit as st
from dotenv import load_dotenv
load_dotenv()
from urllib.parse import quote

DB = "referral_booster.db"
REFERRAL_URL = os.getenv("REFERRAL_URL", "https://t.me/DOREVueBot?start=pk3tSrJ6QB2ezfei")

def db():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT, platform TEXT, destination TEXT,
        content TEXT, status TEXT, remote_id TEXT, created_at TEXT, result TEXT
    )""")
    return con

def log(platform, destination, content, status, remote_id="", result=""):
    with db() as con:
        con.execute("INSERT INTO posts(platform,destination,content,status,remote_id,created_at,result) VALUES(?,?,?,?,?,?,?)",
                    (platform, destination, content, status, remote_id,
                     datetime.datetime.now().isoformat(timespec="seconds"), result))

def post_telegram(chat_id, text):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token: raise RuntimeError("Manca TELEGRAM_BOT_TOKEN")
    r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      json={"chat_id": chat_id, "text": text, "disable_web_page_preview": False}, timeout=20)
    r.raise_for_status()
    data = r.json()
    if not data.get("ok"): raise RuntimeError(str(data))
    return str(data["result"]["message_id"])

def post_facebook(text):
    page_id, token = os.getenv("FACEBOOK_PAGE_ID"), os.getenv("FACEBOOK_PAGE_ACCESS_TOKEN")
    if not page_id or not token: raise RuntimeError("Mancano FACEBOOK_PAGE_ID o FACEBOOK_PAGE_ACCESS_TOKEN")
    r = requests.post(f"https://graph.facebook.com/v27.0/{page_id}/feed",
                      data={"message": text, "access_token": token}, timeout=20)
    r.raise_for_status()
    return str(r.json().get("id", ""))

def reddit_token():
    client, secret = os.getenv("REDDIT_CLIENT_ID"), os.getenv("REDDIT_CLIENT_SECRET")
    refresh = os.getenv("REDDIT_REFRESH_TOKEN")
    if not all([client, secret, refresh]): raise RuntimeError("Configura le credenziali OAuth Reddit")
    r = requests.post("https://www.reddit.com/api/v1/access_token",
                      auth=(client, secret),
                      data={"grant_type":"refresh_token","refresh_token":refresh},
                      headers={"User-Agent":os.getenv("REDDIT_USER_AGENT","ReferralBooster/1.0 by yourusername")},
                      timeout=20)
    r.raise_for_status()
    return r.json()["access_token"]

def post_reddit(subreddit, title, text):
    token = reddit_token()
    r = requests.post("https://oauth.reddit.com/api/submit",
        data={"sr":subreddit, "kind":"self", "title":title, "text":text, "api_type":"json"},
        headers={"Authorization":f"bearer {token}",
                 "User-Agent":os.getenv("REDDIT_USER_AGENT","ReferralBooster/1.0 by yourusername")},
        timeout=20)
    r.raise_for_status()
    data = r.json()
    errors = data.get("json",{}).get("errors",[])
    if errors: raise RuntimeError(str(errors))
    return str(data.get("json",{}).get("data",{}).get("name",""))

def post_x(text):
    token = os.getenv("X_USER_ACCESS_TOKEN")
    if not token: raise RuntimeError("Manca X_USER_ACCESS_TOKEN con permesso di scrittura")
    r = requests.post("https://api.x.com/2/tweets",
        json={"text":text},
        headers={"Authorization":f"Bearer {token}","Content-Type":"application/json"},
        timeout=20)
    r.raise_for_status()
    return str(r.json().get("data",{}).get("id",""))

st.set_page_config(page_title="Referral Booster", page_icon="🚀", layout="centered")
st.title("🚀 Referral Booster")
st.caption("Pannello di pubblicazione manuale su canali e account che gestisci o dove hai il permesso di pubblicare.")

st.info("Trasparenza: verifica prima le condizioni del programma referral e dichiara eventuali premi/commissioni. Non usare il pannello per spam, messaggi privati non richiesti o pubblicazioni in community che vietano referral.")

with st.sidebar:
    st.header("Configurazione")
    st.write("Inserisci le credenziali nel file `.env` seguendo `.env.example`, poi riavvia l'app.")
    st.code(REFERRAL_URL, language="text")

platform = st.selectbox("Piattaforma", ["Telegram", "Facebook Page", "Reddit", "X"])
destination = ""
title = ""
if platform == "Telegram":
    destination = st.text_input("Chat ID o @username del gruppo/canale (bot già aggiunto)")
elif platform == "Facebook Page":
    destination = os.getenv("FACEBOOK_PAGE_ID", "Configurato tramite .env")
elif platform == "Reddit":
    destination = st.text_input("Subreddit (senza r/)")
    title = st.text_input("Titolo del post", "Condivisione di un'opportunità referral")
else:
    destination = "@account X configurato tramite token"

default_copy = f"Sto condividendo un'opportunità. Se ti interessa, trovi qui il bot Telegram: {REFERRAL_URL}\n\nNota: potrei ricevere un premio referral se completi i requisiti previsti."
content = st.text_area("Testo del post (il link resta cliccabile)", value=default_copy, height=180)
st.caption(f"Link incluso: {REFERRAL_URL}")

agree = st.checkbox("Confermo che il gruppo/pagina/community consente questo contenuto e che ho il diritto di pubblicare.")
if st.button("Pubblica adesso", type="primary", disabled=not agree):
    try:
        if platform == "Telegram":
            if not destination.strip(): raise RuntimeError("Inserisci il Chat ID o @username.")
            remote = post_telegram(destination.strip(), content)
        elif platform == "Facebook Page":
            remote = post_facebook(content)
        elif platform == "Reddit":
            if not destination.strip(): raise RuntimeError("Inserisci il subreddit.")
            remote = post_reddit(destination.strip(), title, content)
        else:
            remote = post_x(content)
        log(platform, destination, content, "published", remote, "OK")
        st.success(f"Pubblicato correttamente. ID: {remote}")
    except Exception as e:
        log(platform, destination, content, "error", "", str(e))
        st.error(f"Pubblicazione non riuscita: {e}")

st.divider()
st.subheader("Storico")
with db() as con:
    rows = con.execute("SELECT created_at, platform, destination, status, remote_id, result FROM posts ORDER BY id DESC LIMIT 30").fetchall()
if rows:
    st.dataframe([{"Data":r[0],"Piattaforma":r[1],"Destinazione":r[2],"Stato":r[3],"ID post":r[4],"Dettaglio":r[5]} for r in rows], use_container_width=True)
else:
    st.write("Nessuna pubblicazione registrata.")
