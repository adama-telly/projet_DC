import pandas as pd
from requests import get
from bs4 import BeautifulSoup as bs
import streamlit as st
import streamlit.components.v1 as components
import time

# --- Fonction BeautifulSoup ---
def scrape_beautifulsoup(n, base_url):
    df = pd.DataFrame()
    for index in range(1, n + 1):
        url = f"{base_url}{index}"
        try:
            res = get(url)
            if res.status_code != 200:
                st.warning(f"Page {index} inaccessible, status code: {res.status_code}")
                continue

            soup = bs(res.content, "html.parser")
            containers = soup.find_all("div", class_="col s6 m4 l3")
            data = []

            for container in containers:
                try:
                    type_produit = container.find("p", class_="ad__card-description").a.text.strip()
                    price = container.find("p", class_="ad__card-price").find("a").contents[0].strip().replace(" ","")
                    address = container.find("p", class_="ad__card-location").find("span").get_text(strip=True)
                    image_lien = container.find("img", class_="ad__card-img")["src"]

                    data.append({
                        "type_produit": type_produit,
                        "price": price,
                        "address": address,
                        "image_lien": image_lien
                    })
                except Exception as e:
                    st.warning(f"Erreur container sur page {index}: {e}")

            df_page = pd.DataFrame(data)
            df = pd.concat([df, df_page], axis=0).reset_index(drop=True)
            st.write(f"Page {index} scrappée")
            time.sleep(0.1)
        except Exception as e:
            st.error(f"Erreur lors de l'accès à {url}: {e}")

    if not df.empty:
        df["price"] = pd.to_numeric(df["price"], errors="coerce")
        df["price"].fillna(df["price"].mean(), inplace=True)
    return df

# --- Interface Streamlit ---
st.title("Application de Scraping et d'Évaluation")

# =====================
# Section 1 : Choix de la source de données
# =====================
st.header("1️⃣ Choisir la source de données")

source = st.radio(
    "Souhaitez-vous récupérer les données depuis :",
    ["Une URL (BeautifulSoup)", "Un fichier CSV Web Scraping"]
)

# --- Option 1 : BeautifulSoup ---
if source == "Une URL (BeautifulSoup)":
    col1, col2 = st.columns([1,3])
    with col1:
        n_bs = st.slider("Nombre de pages à scraper", 1, 119, 10)
        urls_bs = [
            "https://sn.coinafrique.com/categorie/vetements-homme?page=",
            "https://sn.coinafrique.com/categorie/chaussures-homme?page=",
            "https://sn.coinafrique.com/categorie/vetements-enfants?page=",
            "https://sn.coinafrique.com/categorie/chaussures-enfants?page="
        ]
        url_bs = st.selectbox("Choisir la catégorie", urls_bs)
        if st.button("Lancer le scraping"):
            st.session_state['start_bs'] = True
        else:
            st.session_state['start_bs'] = False

    with col2:
        if 'start_bs' in st.session_state and st.session_state['start_bs']:
            st.info("Scraping en cours... ⏳")
            df = scrape_beautifulsoup(n_bs, url_bs)
            if not df.empty:
                st.success("Scraping terminé ! 🎉")
                st.balloons()
                st.dataframe(df)
                csv_data = df.to_csv(index=False).encode("utf-8")
                st.download_button("Télécharger CSV", data=csv_data, file_name="beautifulsoup_data.csv", mime="text/csv")
            else:
                st.warning("Aucune donnée trouvée.")

# --- Option 2 : CSV existant ---
elif source == "Un fichier CSV Web Scraping":
    col1, col2 = st.columns([1,3])
    with col1:
        st.subheader("Sélectionner un CSV existant")
        csv_options = ["scraped_bs.csv", "scraped_ws.csv"]  # adapte avec tes fichiers
        selected_csv = st.selectbox("Fichier CSV", csv_options)
        n_rows = st.slider("Nombre de lignes à afficher", 1, 1000, 20)  # limite l'affichage

    with col2:
        try:
            df_full = pd.read_csv(selected_csv)
            df = df_full.head(n_rows)  # afficher seulement le nombre choisi
            st.success(f"Fichier '{selected_csv}' chargé avec succès ! 🎉")
            st.dataframe(df)
            csv_data = df.to_csv(index=False).encode("utf-8")
            st.download_button("Télécharger ce CSV", data=csv_data, file_name=selected_csv, mime="text/csv")
        except Exception as e:
            st.warning(f"Impossible de lire le fichier {selected_csv}: {e}")

# =====================
# Section 2 : Évaluation
# =====================
st.header("2️⃣ Évaluation de l'application")
choix_formulaire = st.selectbox(
    "Choisissez le formulaire pour évaluer l'application",
    ["Google Forms", "Kobo"]
)

url_google = "https://docs.google.com/forms/d/e/1FAIpQLSc6F9Szy9HDl0Jw3a4oxHvli1hHLu4FgPsl5h9H976b2KDWcQ/viewform?usp=dialog "
url_kobo = "https://ee-eu.kobotoolbox.org/x/bOkqkOJD"

if choix_formulaire == "Google Forms":
    st.subheader("Formulaire Google")
    components.iframe(url_google, height=600, scrolling=True)
elif choix_formulaire == "Kobo":
    st.subheader("Formulaire Kobo")
    components.iframe(url_kobo, height=600, scrolling=True)
