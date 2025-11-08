import streamlit as st           
import pandas as pd              
import plotly.express as px      
from datetime import date        
from pathlib import Path         

st.set_page_config(
    page_title="Suivi Glycémie & Alimentation By Ferdaws",
    page_icon="🍎",                             
    layout="wide"                               
)


DATA_PATH = Path("glyco_data.csv")  


def load_data():
    if DATA_PATH.exists():                         
        df = pd.read_csv(DATA_PATH)                
        df["date"] = pd.to_datetime(df["date"]).dt.date  
        return df                                  
    else:
        return pd.DataFrame(columns=[
            "date", "fasting_glucose", "postprandial_glucose", 
            "activity_minutes", "meal_type", "notes"
        ])

def save_data(df):
    df.to_csv(DATA_PATH, index=False)             
# --- Interface principale ---

st.title("🍎 Suivi Glycémie & Alimentation By Ferdaws")

st.caption("Prototype pour suivre la glycémie, l'activité physique et le type de repas. (outil non médical)")

with st.form("entry_form", clear_on_submit=True):   
    c1, c2, c3 = st.columns(3)                      

    # Colonne 1 : date + glycémie à jeun
    with c1:
        d = st.date_input("Date", value=date.today())              
        fasting = st.text_input("Glycémie à jeun (mmol/L)", placeholder="ex: 5.8")  

    # Colonne 2 : glycémie après repas + activité
    with c2:
        post = st.text_input("Glycémie après repas (mmol/L)", placeholder="ex: 7.2")
        activity = st.number_input("Activité physique (minutes)", min_value=0, max_value=600, value=0, step=5)

    # Colonne 3 : type de repas + notes
    with c3:
        meal_type = st.selectbox("Type de repas principal", [
            "Équilibré", "Riche en glucides", "Riche en lipides", "Collation", "Jeûne / saut de repas"
        ])
        notes = st.text_area("Notes (optionnel)", placeholder="Ex: pâtes le midi, marche 20 min...")

 
    submitted = st.form_submit_button("Enregistrer")


if submitted:
    try:
        entry = {
            "date": d,
            "fasting_glucose": float(fasting) if fasting else None,          
            "postprandial_glucose": float(post) if post else None,          
            "activity_minutes": activity,                                   
            "meal_type": meal_type,                                         
            "notes": notes                                                 
        }

        
        df = load_data()
        
        df = pd.concat([df, pd.DataFrame([entry])], ignore_index=True)
        
        save_data(df)
        
        st.success("Données enregistrées avec succès.")

    except ValueError:
        st.error("Les valeurs de glycémie doivent être des nombres (ex: 5.8).")


df = load_data()   # Recharge les données du CSV

if df.empty:
    st.info("Aucune donnée enregistrée pour le moment.")  
else:
    st.subheader("Historique des données")                
    st.dataframe(df, use_container_width=True)            

    # Conversion des colonnes en nombres pour les graphiques
    for col in ["fasting_glucose", "postprandial_glucose", "activity_minutes"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

  
    col1, col2 = st.columns(2)   # Deux graphiques côte à côte

    # Graphique 1 : glycémie à jeun
    with col1:
        if df["fasting_glucose"].notna().any():
            fig1 = px.line(df, x="date", y="fasting_glucose", markers=True, title="Glycémie à jeun (mmol/L)")
            st.plotly_chart(fig1, use_container_width=True)

    # Graphique 2 : glycémie après repas
    with col2:
        if df["postprandial_glucose"].notna().any():
            fig2 = px.line(df, x="date", y="postprandial_glucose", markers=True, title="Glycémie après repas (mmol/L)")
            st.plotly_chart(fig2, use_container_width=True)

    # Graphique 3 : relation activité ↔ glycémie post-repas
    st.subheader("Activité physique ↔ Glycémie postprandiale")
    if df["postprandial_glucose"].notna().any():
        fig3 = px.scatter(
            df,
            x="activity_minutes",
            y="postprandial_glucose",
            hover_data=["date", "meal_type"],
            title="Relation activité ↔ glycémie après repas"
        )
        st.plotly_chart(fig3, use_container_width=True)
