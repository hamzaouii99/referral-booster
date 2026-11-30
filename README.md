# Referral Booster

Pannello locale per preparare e pubblicare manualmente contenuti referral su Telegram, Facebook Pages, Reddit e X.

## Avvio

1. Installa Python 3.10 o superiore.
2. Estrai lo ZIP e apri il terminale nella cartella.
3. Crea un ambiente virtuale (facoltativo ma consigliato).
4. Esegui `pip install -r requirements.txt`.
5. Copia `.env.example` in `.env` e inserisci i token API.
6. L'app legge automaticamente il file `.env`.
7. Avvia con `streamlit run app.py`.

## Credenziali richieste

- Telegram: token di un bot creato da te con BotFather. Il bot deve essere aggiunto alla chat/canale di destinazione; il bot non può pubblicare in gruppi a cui non è stato aggiunto.
- Facebook: ID Pagina e Page Access Token con permessi appropriati (`pages_manage_posts`, `pages_read_engagement`, `pages_show_list`) e ruolo che consenta di creare contenuti.
- Reddit: app OAuth registrata, refresh token e scope `submit`. Pubblica soltanto in subreddit in cui le regole consentono contenuti referral/promozionali.
- X: User Access Token OAuth con permesso di scrittura. Il token Bearer generico di sola lettura non basta.

## Limiti intenzionali

- Nessun invio massivo a gruppi trovati automaticamente.
- Nessun DM automatico, commento promozionale automatico o aggiramento delle regole delle piattaforme.
- Ogni pubblicazione richiede conferma manuale e una destinazione che gestisci o dove hai il permesso.
- Il programma registra data, piattaforma, destinazione e ID restituito.
- Il sistema non verifica se il programma referral paga davvero: verifica i termini del bot e non promettere guadagni garantiti.

## Riferimenti API

- Telegram Bot API: https://core.telegram.org/bots/api
- Facebook Page Feed: https://developers.facebook.com/docs/graph-api/reference/page/feed/
- Reddit API: https://www.reddit.com/dev/api/
- X API create post: https://docs.x.com/x-api/posts/create-post
