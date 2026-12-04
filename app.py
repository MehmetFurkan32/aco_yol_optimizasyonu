import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import matplotlib.pyplot as plt

from aco import aco_calistir

st.set_page_config(page_title="ACO ile Rota Optimizasyonu", layout="wide")
st.title("🐜 Bursa Liseleri - Karınca Kolonisi ile Rota Optimizasyonu")
st.write("Senaryo 3: Bursa Belediyesi geri dönüşüm aracı, haftalık olarak 12 liseden atık topluyor. "
         "En verimli rotayı Karınca Kolonisi Algoritması (ACO) ile buluyoruz.")

# Veri yükle
okullar_df = pd.read_csv("okullar.csv")
mesafe_df = pd.read_csv("mesafe_matrisi.csv", index_col=0)
mesafe_matrisi = mesafe_df.values
isimler = okullar_df["isim"].tolist()

st.subheader("Okul Listesi")
# Okul listesini 1'den başlayacak şekilde göster
okul_listesi = okullar_df[["isim", "adres", "lat", "lng"]].copy()
okul_listesi.index = range(1, len(okul_listesi) + 1)

st.dataframe(okul_listesi)

# ---- Parametreler (kenar çubuğu) ----
st.sidebar.header("ACO Parametreleri")
karinca_sayisi = st.sidebar.slider("Karınca sayısı", 5, 100, 20)
iterasyon_sayisi = st.sidebar.slider("İterasyon sayısı", 10, 500, 100)
alpha = st.sidebar.slider("Alpha (feromon ağırlığı)", 0.1, 5.0, 1.0)
beta = st.sidebar.slider("Beta (mesafe ağırlığı)", 0.1, 5.0, 3.0)
buharlasma = st.sidebar.slider("Buharlaşma oranı", 0.01, 0.99, 0.5)

if "sonuc" not in st.session_state:
    st.session_state.sonuc = None

if st.sidebar.button("Algoritmayı Çalıştır"):
    with st.spinner("ACO çalışıyor..."):
        en_iyi_tur, en_iyi_mesafe, gecmis = aco_calistir(
            mesafe_matrisi,
            karinca_sayisi=karinca_sayisi,
            iterasyon_sayisi=iterasyon_sayisi,
            alpha=alpha,
            beta=beta,
            buharlasma_orani=buharlasma,
        )
    st.session_state.sonuc = (en_iyi_tur, en_iyi_mesafe, gecmis)

if st.session_state.sonuc is not None:
    en_iyi_tur, en_iyi_mesafe, gecmis = st.session_state.sonuc
    st.success(f"En kısa tur bulundu: {en_iyi_mesafe:.2f} km")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("En Kısa Rota (Harita)")
        orta_lat = okullar_df["lat"].mean()
        orta_lng = okullar_df["lng"].mean()
        harita = folium.Map(location=[orta_lat, orta_lng], zoom_start=12)

        rota_koordinatlari = [
            (okullar_df.loc[i, "lat"], okullar_df.loc[i, "lng"]) for i in en_iyi_tur
        ]

        for sira, i in enumerate(en_iyi_tur[:-1], start=1):
            folium.Marker(
                location=(okullar_df.loc[i, "lat"], okullar_df.loc[i, "lng"]),
                popup=f"{sira}. {okullar_df.loc[i, 'isim']}",
                tooltip=str(sira),
            ).add_to(harita)

        folium.PolyLine(rota_koordinatlari, color="red", weight=3).add_to(harita)
        st_folium(harita, width=700, height=500)

    with col2:
        st.subheader("İterasyonlara Göre En Kısa Mesafe")
        fig, ax = plt.subplots()
        ax.plot(gecmis)
        ax.set_xlabel("İterasyon")
        ax.set_ylabel("En Kısa Mesafe (km)")
        ax.set_title("ACO Yakınsama Grafiği")
        st.pyplot(fig)

    st.subheader("Rota Sırası")
    for sira, i in enumerate(en_iyi_tur, start=1):
        st.write(f"{sira}. {isimler[i]}")
else:
    st.info("Sol taraftan parametreleri ayarlayıp 'Algoritmayı Çalıştır' butonuna bas.")