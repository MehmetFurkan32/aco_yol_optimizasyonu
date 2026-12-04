import numpy as np
import pandas as pd
import random


def aco_calistir(mesafe_matrisi, karinca_sayisi=20, iterasyon_sayisi=100,
                  alpha=1.0, beta=3.0, buharlasma_orani=0.5, Q=100):
    """
    mesafe_matrisi: NxN numpy array (km)
    Döner: en_iyi_tur (indeks listesi), en_iyi_mesafe (km), gecmis (her iterasyondaki en iyi mesafe)
    """
    n = len(mesafe_matrisi)
    feromon = np.ones((n, n))  # başlangıçta her kenarda eşit feromon
    gorunurluk = 1 / (mesafe_matrisi + 1e-10)  # kısa mesafe = daha çekici
    np.fill_diagonal(gorunurluk, 0)

    en_iyi_tur = None
    en_iyi_mesafe = float("inf")
    gecmis = []

    for _ in range(iterasyon_sayisi):
        tum_turlar, tum_mesafeler = [], []

        for _ in range(karinca_sayisi):
            ziyaret_edilmedi = list(range(n))
            baslangic = random.choice(ziyaret_edilmedi)
            tur = [baslangic]
            ziyaret_edilmedi.remove(baslangic)

            while ziyaret_edilmedi:
                simdiki = tur[-1]
                olasiliklar = [
                    (feromon[simdiki][aday] ** alpha) * (gorunurluk[simdiki][aday] ** beta)
                    for aday in ziyaret_edilmedi
                ]
                toplam = sum(olasiliklar)
                if toplam == 0:
                    secilen = random.choice(ziyaret_edilmedi)
                else:
                    olasiliklar = [o / toplam for o in olasiliklar]
                    secilen = random.choices(ziyaret_edilmedi, weights=olasiliklar, k=1)[0]

                tur.append(secilen)
                ziyaret_edilmedi.remove(secilen)

            tur.append(baslangic)  # başa dön
            tur_mesafesi = sum(mesafe_matrisi[tur[i]][tur[i + 1]] for i in range(len(tur) - 1))

            tum_turlar.append(tur)
            tum_mesafeler.append(tur_mesafesi)

            if tur_mesafesi < en_iyi_mesafe:
                en_iyi_mesafe = tur_mesafesi
                en_iyi_tur = tur

        feromon *= (1 - buharlasma_orani)  # buharlaşma

        for tur, mesafe in zip(tum_turlar, tum_mesafeler):  # yeni feromon ekleme
            katki = Q / mesafe
            for i in range(len(tur) - 1):
                a, b = tur[i], tur[i + 1]
                feromon[a][b] += katki
                feromon[b][a] += katki

        gecmis.append(en_iyi_mesafe)

    return en_iyi_tur, en_iyi_mesafe, gecmis


if __name__ == "__main__":
    mesafe_df = pd.read_csv("mesafe_matrisi.csv", index_col=0)
    isimler = mesafe_df.index.tolist()
    mesafe_matrisi = mesafe_df.values

    en_iyi_tur, en_iyi_mesafe, gecmis = aco_calistir(mesafe_matrisi)

    print("En iyi tur (okul isimleri):")
    for i in en_iyi_tur:
        print(" ->", isimler[i])
    print(f"\nToplam mesafe: {en_iyi_mesafe:.2f} km")