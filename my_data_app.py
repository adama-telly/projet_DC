import streamlit as st
import pandas as pd
from bs4 import BeautifulSoup as bs
from requests import get
import base64
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import streamlit as st
import streamlit.components.v1 as components




st.markdown("<h1 style='text-align: center; color: black;'>My First App: From Zero to Hero</h1>", unsafe_allow_html=True)

st.markdown("""
This app performs web scraping of data from Dakar clothing and shoes across multiple pages. Users can also download the scraped data directly from the app without having to scrape it again.
* **Python libraries:** base64, pandas, streamlit, requests, bs4,numpy, matplotlib.pyplot
* **Data source:** [Expat-vetements-chaussures](https://sn.coinafrique.com/) -- [Dakar-vetement-chaussure](https://https://sn.coinafrique.com/categorie/vetements-homme?page=1
""")


# Background function
def add_bg_from_local(image_file):
    with open(image_file, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read())
    st.markdown(
    f"""
    <style>
    .stApp {{
        background-image: url(data:image/{"jpg"};base64,{encoded_string.decode()});
        background-size: cover
    }}
    </style>
    """,
    unsafe_allow_html=True
    )

# Web scraping of Vehicles data on expat-dakar
@st.cache_data

def convert_df(df):
    # IMPORTANT: Cache the conversion to prevent computation on every rerun
    return df.to_csv().encode('utf-8')


def load(dataframe, title, key, key1) :
    # Créer 3 colonnes avec celle du milieu plus large
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        if st.button(title, key1):
            st.subheader('Display data dimension')
            st.write('Data dimension: ' + str(dataframe.shape[0]) + ' rows and ' + str(dataframe.shape[1]) + ' columns.')
            st.dataframe(dataframe)

            csv = convert_df(dataframe)

            st.download_button(
                label="Download data as CSV",
                data=csv,
                file_name='Data.csv',
                mime='text/csv',
                key = key)

def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

# Fonction for web scraping all data
def scrape_all_data(n, base_url):
  # create a empty dataframe df
  df=pd.DataFrame()
  # loop over pages indexes
  for index in range(1,int(n)+1):
    url = f'{base_url}{index}'
    #scrape the following informations:
    # get the html code of the page using the get function requests
    res=get(url)
    # store the html code in a beautifulsoup objet with a html parser (a parser allows to easily navigate through the html code)
    soup=bs(res.content,'html.parser')
    # get all containers that contains the informations of each car
    containers=soup.find_all('div', 'col s6 m4 l3')
    data = []
    for container in containers:
      try:
        #V1: type habits, V2 : price, V3 : address , V4 : image_lien
        type_produit=container.find('p','ad__card-description').a.text
        #print(type_habits)
        #V2 : price
        price=container.find('p','ad__card-price').find('a').contents[0].strip().replace(' ','')
        #V3 : address
        #print(price)
        address=container.find('p','ad__card-location').find('span').get_text(strip=True)
        #print(address)
        #V4 : image_lien
        image_lien=container.find('img','ad__card-img')['src']
        #print(image_lien)
        dic={'type_produit':type_produit,
            'price':price,
            'address':address,
            'image_lien':image_lien
            }
        data.append(dic)
      except:
        pass
    DF = pd.DataFrame(data)
    df = pd.concat([df, DF], axis = 0).reset_index(drop = True)
    df["price"] = pd.to_numeric(df["price"], errors="coerce").astype("float")
    df.fillna(df.price.mean(), inplace = True)
  return df
st.sidebar.header('User Input Features')
Pages = st.sidebar.selectbox('Pages indexes', list([int(p) for p in np.arange(2, 600)]))
Choices = st.sidebar.selectbox('Options', ['Scrape data using beautifulSoup', 'Download scraped data', 'Dashbord of the data', 'Evaluate the App'])
add_bg_from_local('images/img_file3.jpg') 

local_css('style.css')  

if Choices=='Scrape data using beautifulSoup':

    vetement_homme_data_mul_pag = scrape_all_data(Pages,'https://sn.coinafrique.com/categorie/vetements-homme?page=')
    chaussures_homme_data_mul_pag = scrape_all_data(Pages,'https://sn.coinafrique.com/categorie/chaussures-homme?page=')
    vetement_enfants_data_mul_pag = scrape_all_data(Pages,'https://sn.coinafrique.com/categorie/vetements-enfants?page=')
    chaussures_enfant_data_mul_pag = scrape_all_data(Pages,'https://sn.coinafrique.com/categorie/chaussures-enfants?page=')
    
    load(vetement_homme_data_mul_pag, 'vetement_homme data', '1', '101')
    load(chaussures_homme_data_mul_pag, 'chaussures_homme data', '2', '102')
    load(vetement_enfants_data_mul_pag, 'vetement_enfants data', '3', '103')
    load(chaussures_enfant_data_mul_pag, 'chaussures_enfant data', '4', '104')

elif Choices == 'Download scraped data': 
     vetement_homme = pd.read_csv('vetement_homme_data.csv')
     chaussures_homme = pd.read_csv('chaussures_homme_data.csv')
     vetement_enfant = pd.read_csv('vetement_enfant_data.csv')
     chaussures_enfant = pd.read_csv('chaussures_enfant_data.csv')

     load(vetement_homme, 'vetement_homme data', '1', '101')
     load(chaussures_homme, 'chaussures_homme data', '2', '102')
     load(vetement_enfant, 'vetement_enfant data', '3', '103')
     load(chaussures_enfant, 'chaussures_enfant data', '3', '104')

elif  Choices == 'Dashbord of the data': 
    df1 = scrape_all_data(Pages,'https://sn.coinafrique.com/categorie/vetements-homme?page=')
    df2 = scrape_all_data(Pages,'https://sn.coinafrique.com/categorie/chaussures-homme?page=')
    df3 = scrape_all_data(Pages,'https://sn.coinafrique.com/categorie/vetements-enfants?page=')
    df4 = scrape_all_data(Pages,'https://sn.coinafrique.com/categorie/chaussures-enfants?page=')
    
    col1, col2= st.columns(2)
    with col1:
        plot1 = plt.figure(figsize=(9,7))

        top5 = df1.address.value_counts()[:5]

        colors = plt.cm.Pastel1.colors  # palette douce

        plt.pie(
            top5.values,
            labels=top5.index,
            autopct='%1.1f%%',
            startangle=90,
            colors=colors,
            textprops={'fontsize': 12}        # taille du texte
        )

        plt.title(
            "Répartition circulaire des 5 marques d'habits homme les plus vendus",
            fontsize=14,
            fontweight='bold'
        )

        # Option donut (retirer si tu veux un pie normal)
        centre_circle = plt.Circle((0,0), 0.70, fc='white')
        fig = plt.gcf()
        fig.gca().add_artist(centre_circle)

        st.pyplot(plot1)

    with col2:
        plot2= plt.figure(figsize=(11,7))
        color = (0.2, # redness
                 0.4, # greenness
                 0.2, # blueness
                 0.6 # transparency
                 )
        plt.bar(df1.address.value_counts()[:5].index, df1.address.value_counts()[:5].values, color = color)
        plt.title("cinq marque d' habits homme les plus vendus")
        plt.xlabel('type_produit')
        st.pyplot(plot2)
    col3, col4= st.columns(2)

    with col3:
        if ("address" in df3.columns) and ("price" in df3.columns):

            df_group = df3.groupby("address")["price"].mean().reset_index()

            plot3 = plt.figure(figsize=(11,7))
            sns.lineplot(data=df_group, x="address", y="price")

            plt.title("Prix moyen selon l'adresse (vêtements enfants)")
            plt.xlabel("Adresse")
            plt.ylabel("Prix moyen")
            plt.xticks(rotation=45)
            plt.tight_layout()

            st.pyplot(plot3)
        else:
            st.error("Les colonnes 'address' ou 'price' manquent dans df3.")


    with col4:
        if ("address" in df4.columns) and ("price" in df4.columns):
            
            # Calcul du prix moyen par adresse
            df_group4 = df4.groupby("address")["price"].mean().reset_index()
            
            # Création de la figure identique à col3
            plot4 = plt.figure(figsize=(11,7))
            sns.lineplot(data=df_group4, x="address", y="price")
            
            plt.title("Prix moyen selon l'adresse (chaussures enfants)")
            plt.xlabel("Adresse")
            plt.ylabel("Prix moyen")
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            st.pyplot(plot4)
        else:
            st.error("Les colonnes 'address' ou 'price' manquent dans df4.")





else :
    # components.html("""
    # <iframe src="https://ee.kobotoolbox.org/i/y3pfGxMz" width="800" height="1100"></iframe>
    # """,height=1100,width=800)
    st.markdown("<h3 style='text-align: center;'>Give your Feedback</h3>", unsafe_allow_html=True)

    # centrer les deux boutons
    col1, col2 = st.columns(2)

    with col1:
        if st.button("Kobo Evaluation Form"):
            st.markdown(
                '<meta http-equiv="refresh" content="0; url=https://ee-eu.kobotoolbox.org/x/bOkqkOJD">',
                unsafe_allow_html=True
            )

    with col2:
        if st.button("Google Forms Evaluation"):
            st.markdown(
                '<meta http-equiv="refresh" content="0; url=https://docs.google.com/forms/d/e/1FAIpQLSc6F9Szy9HDl0Jw3a4oxHvli1hHLu4FgPsl5h9H976b2KDWcQ/viewform?usp=dialog">',
                unsafe_allow_html=True
            )







 












