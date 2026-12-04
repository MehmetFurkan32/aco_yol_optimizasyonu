import os
import time
import googlemaps
import pandas as pd
from dotenv import load_dotenv

# .env dosyasındaki API anahtarını yükle
load_dotenv()
API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

gmaps = googlemaps.Client(key=API_KEY)

# Senaryo3: Bursa'daki 12 lise
okullar = [
    "Bursa Anadolu Lisesi, Bursa",
    "Bursa Kız Lisesi, Bursa",
    "Bursa Lisesi, Tophane, Bursa",
    "Bursa Fen Lisesi, Bursa",
    "Osmangazi Gazi Anadolu Lisesi, Akpınar Mahallesi, Armağan Caddesi No:1, Osmangazi, Bursa, Türkiye",
    "Ulubatlı Hasan Anadolu Lisesi, Yıldırım, Bursa",
    "Çamlıca Anadolu Lisesi, Nilüfer, Bursa",
    "Bursa Hürriyet Anadolu Lisesi, Hürriyet Mahallesi 11. Okul Sokak No:5, Osmangazi, Bursa, Türkiye",
    "Bursa Merkez Anadolu İmam Hatip Lisesi, Yıldırım, Bursa",
    "Çelebi Mehmet Anadolu Lisesi, Bursa",
    "Ali Osman Sönmez Anadolu Lisesi, Bursa",
    "Gürsu Borsa İstanbul Anadolu Lisesi, Gürsu, Bursa",
]

def koordinat_bul(yer_adi):
    sonuc = gmaps.geocode(yer_adi)
    if not sonuc:
        print(f"UYARI: '{yer_adi}' bulunamadı, kontrol et!")
        return None
    konum = sonuc[0]["geometry"]["location"]
    tam_adres = sonuc[0]["formatted_address"]
    return konum["lat"], konum["lng"], tam_adres

# 1) Koordinatları bul
veriler = []
for okul in okullar:
    sonuc = koordinat_bul(okul)
    if sonuc:
        lat, lng, adres = sonuc
        veriler.append({"isim": okul, "lat": lat, "lng": lng, "adres": adres})
    time.sleep(0.2)  # API'yi yormamak için küçük bekleme

df = pd.DataFrame(veriler)
print(df)
df.to_csv("okullar.csv", index=False)
print(f"\n{len(df)} okul başarıyla bulundu ve okullar.csv dosyasına kaydedildi.")

# ---- Mesafe matrisi (Routes API) ----
import requests
import numpy as np

waypoints = [
    {"waypoint": {"location": {"latLng": {"latitude": row.lat, "longitude": row.lng}}}}
    for row in df.itertuples()
]

url = "https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix"
headers = {
    "Content-Type": "application/json",
    "X-Goog-Api-Key": API_KEY,
    "X-Goog-FieldMask": "originIndex,destinationIndex,distanceMeters,duration,condition",
}
body = {
    "origins": waypoints,
    "destinations": waypoints,
    "travelMode": "DRIVE",
    "routingPreference": "TRAFFIC_UNAWARE",
}

response = requests.post(url, headers=headers, json=body)
response.raise_for_status()
sonuclar = response.json()

n = len(df)
mesafe_matrisi = np.zeros((n, n))

for eleman in sonuclar:
    i = eleman["originIndex"]
    j = eleman["destinationIndex"]
    mesafe_matrisi[i][j] = eleman.get("distanceMeters", 0) / 1000  # km

mesafe_df = pd.DataFrame(mesafe_matrisi, index=df["isim"], columns=df["isim"])
mesafe_df.to_csv("mesafe_matrisi.csv")
mesafe_df.index = range(1, n + 1)
mesafe_df.columns = range(1, n + 1)
print("\n--- Mesafe Matrisi (km) ---")
print(mesafe_df.round(1))
print("\nMesafe matrisi mesafe_matrisi.csv dosyasına kaydedildi.")