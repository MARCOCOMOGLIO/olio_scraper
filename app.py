import streamlit as st
import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi
import pandas as pd
import yfinance as yf
from statsmodels.tsa.arima.model import ARIMA
import datetime
from transformers import pipeline
import requests
from bs4 import BeautifulSoup
import plotly.graph_objs as go
import time

st.set_page_config(
    page_title="Oil Price Video Scraper",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for a PS5 / Marathon Cyberpunk Gaming Aesthetic (Yellow/Orange Theme)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;600;700&family=Orbitron:wght@500;700;900&display=swap');

    /* Main Background & Text */
    .stApp {
        background-color: #0b0f19;
        background-image: 
            radial-gradient(circle at 10% 20%, rgba(255, 204, 0, 0.05) 0%, transparent 40%),
            radial-gradient(circle at 90% 80%, rgba(255, 68, 0, 0.05) 0%, transparent 40%),
            linear-gradient(rgba(11, 15, 25, 0.9), rgba(11, 15, 25, 0.9)),
            repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(255, 204, 0, 0.03) 2px, rgba(255, 204, 0, 0.03) 4px);
        color: #e2e8f0;
        font-family: 'Rajdhani', sans-serif;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Orbitron', sans-serif;
        color: #fff;
        text-transform: uppercase;
        letter-spacing: 2px;
        text-shadow: 0 0 10px rgba(255, 204, 0, 0.5);
    }
    
    h1 {
        border-bottom: 2px solid #ffcc00;
        padding-bottom: 10px;
        display: inline-block;
    }

    /* Sidebars */
    [data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.9);
        border-right: 1px solid rgba(255, 204, 0, 0.2);
        box-shadow: inset -5px 0 15px rgba(0, 0, 0, 0.5);
    }

    /* Primary Action Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #ffcc00 0%, #ff8800 100%);
        color: #000;
        font-family: 'Orbitron', sans-serif;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1px;
        border: 1px solid #fff;
        border-radius: 4px;
        padding: 0.75rem 2rem;
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        box-shadow: 0 0 15px rgba(255, 204, 0, 0.4), inset 0 0 10px rgba(255,255,255,0.5);
        clip-path: polygon(10px 0, 100% 0, 100% calc(100% - 10px), calc(100% - 10px) 100%, 0 100%, 0 10px);
    }
    
    .stButton>button:hover {
        background: linear-gradient(135deg, #fff 0%, #ffcc00 100%);
        box-shadow: 0 0 25px rgba(255, 204, 0, 0.8);
        transform: scale(1.02);
        color: #000;
        border-color: #ffcc00;
    }

    /* Custom Cards (Video & News) */
    .video-card {
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(255, 204, 0, 0.3);
        border-left: 4px solid #ff4400;
        border-radius: 4px;
        padding: 20px;
        margin-bottom: 20px;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .video-card::before {
        content: '';
        position: absolute;
        top: 0; left: -100%;
        width: 50%; height: 100%;
        background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.1), transparent);
        transform: skewX(-20deg);
        transition: 0.5s;
    }
    
    .video-card:hover::before {
        left: 150%;
    }
    
    .video-card:hover {
        border-color: #ffcc00;
        box-shadow: 0 0 20px rgba(255, 204, 0, 0.2);
        transform: translateX(5px);
    }
    
    .video-card a {
        color: #ffcc00 !important;
        font-family: 'Orbitron', sans-serif;
        text-transform: uppercase;
        font-size: 1.1em;
        letter-spacing: 1px;
    }
    
    .video-card p {
        color: #94a3b8;
        font-family: 'Rajdhani', sans-serif;
        font-size: 1.1em;
        margin-top: 8px;
    }

    /* Metrics (KPIs) */
    [data-testid="stMetricValue"] {
        font-family: 'Orbitron', sans-serif;
        color: #ffcc00;
        text-shadow: 0 0 10px rgba(255, 204, 0, 0.3);
        font-size: 2rem !important;
    }
    [data-testid="stMetricLabel"] {
        font-family: 'Rajdhani', sans-serif;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-size: 1rem !important;
    }

    /* Text inputs & selects */
    .stTextInput>div>div>input, .stSelectbox>div>div>div {
        background-color: rgba(15, 23, 42, 0.8);
        border: 1px solid #475569;
        color: #e2e8f0;
        font-family: 'Rajdhani', sans-serif;
        border-radius: 2px;
    }
    
    .stTextInput>div>div>input:focus, .stSelectbox>div>div>div:focus {
        border-color: #ffcc00;
        box-shadow: 0 0 10px rgba(255, 204, 0, 0.2);
    }
    
    /* Info & Warning blocks */
    .stAlert {
        background: rgba(15, 23, 42, 0.8) !important;
        border: 1px solid rgba(255, 204, 0, 0.3) !important;
        border-left: 4px solid #ffcc00 !important;
        color: #e2e8f0 !important;
        font-family: 'Rajdhani', sans-serif;
        font-size: 1.2em;
    }
    
    hr {
        border-color: rgba(255, 204, 0, 0.2);
        box-shadow: 0 0 5px rgba(255, 204, 0, 0.5);
    }
</style>
""", unsafe_allow_html=True)

st.title("🛢️ TERMINAL: OIL DATA UPLINK")
st.markdown("ESTRAZIONE PARAMETRI DI MERCATO E DECODIFICA TRASMISSIONI OLO-VIDEO (YOUTUBE).")

# Sidebar for settings
with st.sidebar:
    st.header("Impostazioni di Ricerca")
    query = st.text_input("Query di ricerca", value="andamento prezzo petrolio")
    num_results = st.slider("Numero di video da analizzare", min_value=1, max_value=20, value=5)
    language = st.selectbox("Lingua dei sottotitoli", ["it", "en"])

# --- Data and Prediction Logic ---
@st.cache_data(ttl=3600)
def get_oil_data(symbol="CL=F", period="1y"):
    """Fetch historical oil data using yfinance with retries and custom session to avoid 429 Rate Limits"""
    session = requests.Session()
    # Adding a generic user-agent often helps bypass basic rate limits imposed on default Python requests
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    })
    
    max_retries = 3
    base_wait = 2
    
    for attempt in range(max_retries):
        try:
            ticker = yf.Ticker(symbol, session=session)
            hist = ticker.history(period=period)
            
            if hist is not None and not hist.empty:
                hist.reset_index(inplace=True)
                # Convert timezone-aware datetimes to timezone-naive
                hist['Date'] = pd.to_datetime(hist['Date']).dt.tz_localize(None)
                return hist[['Date', 'Close']]
            
        except Exception as e:
            if "Too Many Requests" in str(e) or "Rate limited" in str(e) or "429" in str(e):
                st.toast(f"⚠️ Rate limit yfinance superato. Tentativo {attempt + 1}/{max_retries} tra {base_wait}s...")
                time.sleep(base_wait)
                base_wait *= 2  # Exponential backoff
            else:
                st.error(f"Errore nel fetch dei dati storici: {e}")
                return None
                
    st.error("Raggiunto il limite massimo di tentativi API per i dati storici (Too Many Requests). Riprova tra 1-2 ore.")
    return None

def predict_oil_price(df):
    """Predict 15d, 1m (30d), 3m (90d), 1y (365d) trajectories using ARIMA(5,1,0) model"""
    if df is None or len(df) < 50:
        return None, None
        
    y = df['Close'].values
    
    # Fit ARIMA model
    try:
        # ARIMA(p,d,q) - p: autoregressive, d: differencing, q: moving average
        model = ARIMA(y, order=(5, 1, 0)) # Standard configuration for economic time series
        model_fit = model.fit()
    except Exception as e:
        print(f"Errore nel training ARIMA: {e}")
        return None, None
    
    last_date = df['Date'].iloc[-1]
    last_price = df['Close'].iloc[-1]
    
    # Future points
    future_days_add = [15, 30, 90, 365]
    future_labels = ["15 Giorni", "1 Mese", "3 Mesi", "1 Anno"]
    
    predictions = []
    
    # Predict all 365 days into the future at once
    try:
        forecast_values = model_fit.forecast(steps=365)
    except Exception as e:
        print(f"Errore nella previsione ARIMA: {e}")
        return None, None
        
    future_dates = [last_date + datetime.timedelta(days=i+1) for i in range(365)]
    
    for days_ahead in future_days_add:
        pred_price = forecast_values[days_ahead - 1]
        target_date = future_dates[days_ahead - 1]
        
        predictions.append({
            "label": future_labels[future_days_add.index(days_ahead)],
            "date": target_date.strftime("%Y-%m-%d"),
            "predicted_price": round(pred_price, 2),
            "trend": "📈" if pred_price >= last_price else "📉",
            "delta_pct": round(((pred_price - last_price) / last_price) * 100, 2)
        })
        
    # Prepare trajectory line data for plotting (all 365 steps)
    traj_df = pd.DataFrame({
        'Date': future_dates,
        'Predicted_Close': forecast_values
    })
    
    return predictions, traj_df

# --- YouTube Logic ---
# --- News & Sentiment Logic ---
@st.cache_resource
def get_sentiment_analyzer():
    # Use a multilingual lightweight model for Italian
    return pipeline("sentiment-analysis", model="nlptown/bert-base-multilingual-uncased-sentiment")

@st.cache_data(ttl=3600)
def get_sole24ore_news():
    """Scrape recent news about oil from Il Sole 24 Ore using their site-search or topic pages"""
    # Sole 24 Ore has a topic page for Petrolio
    url = "https://argomenti.ilsole24ore.com/petrolio.html"
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return []
            
        soup = BeautifulSoup(response.text, 'html.parser')
        # Find article headlines - typical Sole24Ore DOM
        articles = []
        for item in soup.find_all('h3', class_='hentry__title')[:5]:
            link = item.find('a')
            if link:
                title = link.get_text(strip=True)
                href = link.get('href')
                if not href.startswith('http'):
                    href = "https://www.ilsole24ore.com" + href
                articles.append({'title': title, 'url': href})
                
        return articles
    except Exception as e:
        print(f"Scraping error: {e}")
        return []

def aggregate_sentiment(texts):
    """Run sentiment analysis on a list of texts and return a summary.
    A positive sentiment text usually praises rising prices/good market (Bullish).
    For a consumer, rising prices are NEGATIVE, falling prices are POSITIVE.
    """
    if not texts:
        return "N/A"
    
    analyzer = get_sentiment_analyzer()
    total_score = 0
    valid_texts = [t[:512] for t in texts if len(t.strip()) > 50] # Bert has 512 token limit
    
    if not valid_texts:
        return "Neutrale (Dati insufficienti)"
        
    results = analyzer(valid_texts)
    
    # Model returns 1 star to 5 stars
    star_sum = 0
    for res in results:
        stars = int(res['label'].split(' ')[0])
        star_sum += stars
        
    avg_stars = star_sum / len(valid_texts)
    
    # Invert the logic: High stars = Bullish oil = Bad for consumer
    if avg_stars >= 3.5:
        return "Negativo (Il prezzo salirà) 📉"
    elif avg_stars <= 2.5:
        return "Positivo (Il prezzo scenderà) 📈"
    else:
        return "Neutrale (Stabile) ⚖️"
def search_videos(query, limit):
    try:
        ydl_opts = {
            'extract_flat': 'in_playlist',
            'quiet': True,
            'no_warnings': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            result = ydl.extract_info(f"ytsearch{limit}:{query}", download=False)
            if 'entries' in result:
                return result['entries']
            return []
    except Exception as e:
        st.error(f"Errore nella ricerca dei video tramite yt-dlp: {e}")
        return []

def get_transcript(video_id, langs):
    try:
        api = YouTubeTranscriptApi()
        fetched = api.fetch(video_id, langs)
        transcript = fetched.to_raw_data()
        return "\n".join([item['text'] for item in transcript]).replace('&amp;', '&').replace('&#39;', "'")
    except Exception as e:
        return f"Trascrizione non disponibile: {e}"

if st.button("Cerca e Analizza Analisi Dati e Video", use_container_width=True):
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📈 Andamento e Previsioni (WTI Crude Oil)")
        with st.spinner("Scaricamento dati storici e calcolo previsioni..."):
            preds = None
            hist_data = get_oil_data()
            if hist_data is not None:
                preds, traj_df = predict_oil_price(hist_data)
                
                # Plot historical + trajectory
                fig = go.Figure()
                # fix line width syntax issue as well
                fig.add_trace(go.Scatter(x=hist_data['Date'], y=hist_data['Close'], mode='lines', name='Storico', line={'color': '#ffcc00', 'width': 3}))
                if traj_df is not None:
                    fig.add_trace(go.Scatter(x=traj_df['Date'], y=traj_df['Predicted_Close'], mode='lines', name='Previsione (ARIMA)', line={'color': '#ff4400', 'dash': 'dash', 'width': 3}))
                
                fig.update_layout(
                    title="Prezzo Petrolio (WTI) - Storico & Previsioni", 
                    xaxis_title="Data", 
                    yaxis_title="Prezzo USD",
                    template="plotly_dark",
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(15,23,42,0.6)',
                    font=dict(family="Rajdhani", color="#e2e8f0"),
                    title_font=dict(family="Orbitron", color="#ffcc00"),
                    legend=dict(bgcolor="rgba(0,0,0,0)"),
                    margin=dict(l=20, r=20, t=40, b=20)
                )
                
                # Update axis grid colors for cyberpunk feel
                fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(255, 204, 0, 0.1)', zerolinecolor='rgba(255, 204, 0, 0.3)')
                fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(255, 204, 0, 0.1)', zerolinecolor='rgba(255, 204, 0, 0.3)')

                st.plotly_chart(fig, use_container_width=True)
                
                if preds:
                    cols = st.columns(4)
                    for i, p in enumerate(preds):
                        cols[i].metric(label=f"Previsione: {p['label']}", value=f"${p['predicted_price']}", delta=f"{p['delta_pct']}% {p['trend']}")
                        
            else:
                st.warning("Dati storici del petrolio non disponibili in questo momento.")
                
        st.markdown("---")
        st.subheader("📰 Ultime Notizie dal Sole 24 Ore")
        with st.spinner("Scraping ultime notizie..."):
            news = get_sole24ore_news()
            if news:
                for n in news:
                    st.markdown(f"- 📰 [{n['title']}]({n['url']})")
            else:
                st.info("Nessuna notizia rilevante trovata sul Sole 24 Ore oggi.")

    with col2:
        st.subheader("🔍 Analisi Video e Sentiment")
        with st.spinner(f"Ricerca di '{query}' su YouTube..."):
            videos = search_videos(query, num_results)
            
        all_transcripts = []
        if not videos:
            st.warning("Nessun video YouTube trovato.")
        else:
            st.success(f"Trovati {len(videos)} video!")
            
            for video in videos:
                video_id = video.get('id', '')
                title = video.get('title', 'Titolo Sconosciuto')
                channel = video.get('uploader', 'Canale Sconosciuto')
                views = video.get('view_count', 'N/A')
                if views != 'N/A':
                    views = f"{views:,}"
                published = video.get('upload_date', 'N/A')
                url = f"https://www.youtube.com/watch?v={video_id}"
                
                st.markdown(f"""
                <div class="video-card" style="padding: 10px; margin-bottom: 10px;">
                    <a href="{url}" target="_blank" style="text-decoration: none; color: #1f2937; font-weight: bold;">{title}</a>
                    <p style="color: #6b7280; font-size: 0.8em; margin: 0;">{channel}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Fetch transcript
                transcript_text = get_transcript(video_id, [language, 'en'] if language != 'en' else ['en'])
                if not transcript_text.startswith("Trascrizione non disponibile"):
                    all_transcripts.append(transcript_text)
                    
            st.markdown("---")
            st.subheader("🧠 Sentiment AI e Outlook Integrato")
            with st.spinner("Analisi Sentiment dei video in corso..."):
                sentiment = aggregate_sentiment(all_transcripts)
                
                st.info(f"**Sentiment dei Video Analizzati:** {sentiment}")
                
            # Final Synthesis
            st.markdown("### 🎯 Sintesi Multi-Fattoriale (ARIMA, NLP & Macro)")
            
            # Helper to build the synthesis text
            trend_arima = ""
            if preds is not None and len(preds) > 0:
                delta_anno = float(preds[-1]['delta_pct'])
                if delta_anno > 5:
                    trend_arima = f"Il modello econometrico ARIMA proietta un forte rincaro del **+{delta_anno}%** a 1 anno, indicando tendenze rialziste marcate nei dati storici."
                elif delta_anno > 0:
                    trend_arima = f"Il modello econometrico ARIMA stima un lieve incremento del **+{delta_anno}%** a 1 anno, suggerendo una sostanziale tenuta del prezzo."
                elif delta_anno > -5:
                    trend_arima = f"Il modello econometrico ARIMA calcola una lieve flessione del **{delta_anno}%** a 1 anno."
                else:
                    trend_arima = f"Il modello econometrico ARIMA prevede un ribasso significativo del **{delta_anno}%** a 1 anno, a possibile beneficio dei consumatori."
            else:
                trend_arima = "Dati previsionali non sufficienti per stabilire un trend statistico."
            
            sent_str = sentiment.split(' ')[0].lower()
            if sent_str == "positivo":
                sentiment_text = "Il sentiment delle analisi su YouTube appare **ottimista per i consumatori**, anticipando potenziali ribassi del barile."
            elif sent_str == "negativo":
                sentiment_text = "Il sentiment delle analisi su YouTube è **pessimista per i consumatori**, suggerendo rischi di ulteriori rincari del greggio."
            else:
                sentiment_text = "Le opinioni analizzate su YouTube risultano piuttosto **caute o neutrali**, senza sbilanciarsi su movimenti netti."
                
            news_context = ""
            if news and len(news) > 0:
                news_context = f"Contestualmente, i titoli finanziari recenti (es. *'{news[0]['title']}'*) confermano l'incertezza e la volatilità portate dalle dinamiche macroeconomiche e geopolitiche attuali."
                
            st.info(f"""
            {trend_arima}
            
            {sentiment_text}
            
            {news_context}
            
            **Conclusione:** Utilizza sempre i modelli predittivi come baseline statistica, ma tieni presente che gli shock geopolitici catturati dalle news in tempo reale possono invalidare rapidamente queste traiettorie storiche.
            """)
