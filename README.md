# ACO ile Yol Optimizasyonu - Bursa Liseleri

Bu proje, Bursa Belediyesine bağlı bir geri dönüşüm aracının haftalık olarak
12 farklı liseden atık toplarken en verimli (en kısa) rotayı bulmasını
Karınca Kolonisi Algoritması (ACO) kullanarak çözmektedir.

## Proje Yapısı
- `data_prep.py` : Google Maps API (Geocoding + Routes) ile okulların koordinatlarını ve aralarındaki mesafe matrisini hesaplar.
- `aco.py` : Karınca Kolonisi Algoritmasının (ACO) uygulanması.
- `app.py` : Streamlit tabanlı kullanıcı arayüzü (parametre girişi, harita, yakınsama grafiği).
- `proje.ipynb` : Projenin adım adım anlatıldığı Jupyter Notebook.

## Kurulum
1. Bu repoyu klonlayın.
2. Sanal ortam oluşturup gerekli kütüphaneleri kurun:
pip install -r requirements.txt
3. Kendi Google Maps API anahtarınızı alın ve proje kök dizininde bir `.env` dosyası oluşturup içine şunu yazın:
```
GOOGLE_MAPS_API_KEY=kendi_api_anahtariniz
```
## Çalıştırma
``` 
python data_prep.py
streamlit run app.py
```

## Kullanılan Senaryo
Senaryo 3: Bursa Belediyesine bağlı geri dönüşüm aracı, haftalık olarak 12
farklı liseden atık toplamaktadır. En verimli rota ACO ile belirlenmiştir.
