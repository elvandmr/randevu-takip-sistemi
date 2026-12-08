import json
import os
import numpy as np
import pandas as pd

DOSYA = "randevular.json"

HIZMET_FIYAT = {
    "Masaj": 1200,
    "Pilates": 800,
    "Sauna": 600,
    "Cilt Bakimi": 1500
}

HIZMET_MALIYET = {
    "Masaj": 400,
    "Pilates": 250,
    "Sauna": 150,
    "Cilt Bakimi": 500
}


class Kayit:
    def __init__(self, kayit_id, tarih, saat, durum="Aktif"):
        self.kayit_id = kayit_id
        self.tarih = tarih
        self.saat = saat
        self.durum = durum


class Randevu(Kayit):
    def __init__(self, kayit_id, musteri, tarih, saat, hizmet, durum="Aktif"):
        super().__init__(kayit_id, tarih, saat, durum)
        self.musteri = musteri
        self.hizmet = hizmet

    def sozluk_yap(self):
        return {
            "id": self.kayit_id,
            "musteri": self.musteri,
            "tarih": self.tarih,
            "saat": self.saat,
            "hizmet": self.hizmet,
            "durum": self.durum
        }


def yukle():
    if not os.path.exists(DOSYA):
        return []
    try:
        dosya = open(DOSYA, "r", encoding="utf-8")
        veri = json.load(dosya)
        dosya.close()
        liste = []
        for k in veri:
            r = Randevu(k["id"], k["musteri"], k["tarih"], k["saat"], k["hizmet"], k["durum"])
            liste.append(r)
        return liste
    except Exception:
        print("JSON dosyasi okunamadi.")
        return []


def kaydet(liste):
    try:
        kayitlar = []
        for r in liste:
            kayitlar.append(r.sozluk_yap())
        dosya = open(DOSYA, "w", encoding="utf-8")
        json.dump(kayitlar, dosya, ensure_ascii=False, indent=2)
        dosya.close()
    except Exception:
        print("JSON dosyasina kaydedilemedi.")


def ekle(liste):
    musteri = input("Musteri adi: ").strip()
    tarih = input("Tarih (YYYY-AA-GG): ").strip()
    saat = input("Saat (SS:DD): ").strip()

    if musteri == "" or len(tarih) != 10 or len(saat) != 5:
        print("Bilgiler eksik veya format hatali.")
        return

    hizmetler = ["Masaj", "Pilates", "Sauna", "Cilt Bakimi"]
    sira = 1
    for h in hizmetler:
        print(str(sira) + ". " + h + " (" + str(HIZMET_FIYAT[h]) + " TL)")
        sira = sira + 1

    try:
        secim = int(input("Hizmet no: "))
        hizmet = hizmetler[secim - 1]
    except Exception:
        print("Hatali hizmet secimi.")
        return

    for r in liste:
        if r.tarih == tarih and r.saat == saat and r.durum == "Aktif":
            print("Bu tarih ve saatte zaten aktif randevu var!")
            return

    en_buyuk_id = 0
    for r in liste:
        if r.kayit_id > en_buyuk_id:
            en_buyuk_id = r.kayit_id
    yeni_id = en_buyuk_id + 1

    yeni = Randevu(yeni_id, musteri, tarih, saat, hizmet, "Aktif")
    liste.append(yeni)
    kaydet(liste)
    print("Randevu eklendi. ID:", yeni_id)


def listele(liste):
    if len(liste) == 0:
        print("Kayit yok.")
        return
    for r in liste:
        print("ID:", r.kayit_id, "|", r.musteri, "|", r.tarih, r.saat, "|", r.hizmet, "|", r.durum)


def ara(liste):
    aranan = input("Aranan musteri adi: ").strip().lower()
    bulundu = False
    for r in liste:
        if aranan in r.musteri.lower():
            print("ID:", r.kayit_id, "|", r.musteri, "|", r.tarih, r.saat, "|", r.hizmet, "|", r.durum)
            bulundu = True
    if not bulundu:
        print("Randevu bulunamadi.")


def iptal_et(liste):
    try:
        rid = int(input("Iptal edilecek ID: "))
    except ValueError:
        print("Lutfen sayi girin.")
        return
    for r in liste:
        if r.kayit_id == rid:
            r.durum = "Iptal"
            kaydet(liste)
            print("Randevu iptal edildi.")
            return
    print("ID bulunamadi.")


def tamamla(liste):
    try:
        rid = int(input("Tamamlanacak ID: "))
    except ValueError:
        print("Lutfen sayi girin.")
        return
    for r in liste:
        if r.kayit_id == rid:
            r.durum = "Tamamlandi"
            kaydet(liste)
            print("Randevu tamamlandi.")
            return
    print("ID bulunamadi.")


def gelir_kar(liste):
    hizmet_sutunu = []
    gelir_sutunu = []
    kar_sutunu = []

    for r in liste:
        if r.durum == "Tamamlandi":
            gelir = HIZMET_FIYAT[r.hizmet]
            maliyet = HIZMET_MALIYET[r.hizmet]
            kar = gelir - maliyet
            hizmet_sutunu.append(r.hizmet)
            gelir_sutunu.append(gelir)
            kar_sutunu.append(kar)

    if len(gelir_sutunu) == 0:
        print("Tamamlanmis randevu yok.")
        return

    gelir_dizi = np.array(gelir_sutunu)
    kar_dizi = np.array(kar_sutunu)

    toplam_gelir = np.sum(gelir_dizi)
    toplam_kar = np.sum(kar_dizi)
    ortalama_ucret = np.mean(gelir_dizi)
    kar_yuzdesi = (toplam_kar / toplam_gelir) * 100

    tablo = pd.DataFrame({
        "Hizmet": hizmet_sutunu,
        "Gelir": gelir_sutunu,
        "Kar": kar_sutunu
    })

    print("\nHizmetlere Gore Ozet:")
    print(tablo.groupby("Hizmet").agg({"Gelir": ["count", "sum"], "Kar": "sum"}))
    print("\nToplam Gelir:", toplam_gelir, "TL")
    print("Toplam Kar:", toplam_kar, "TL")
    print("Kar Yuzdesi: %", round(kar_yuzdesi, 2))
    print("Ortalama Hizmet Ucreti (NumPy):", round(ortalama_ucret, 2), "TL")


def main():
    randevular = yukle()
    while True:
        print("\n1-Ekle  2-Listele  3-Ara  4-Iptal  5-Tamamla  6-Gelir/Kar  0-Cikis")
        secim = input("Seciminiz: ").strip()
        if secim == "1":
            ekle(randevular)
        elif secim == "2":
            listele(randevular)
        elif secim == "3":
            ara(randevular)
        elif secim == "4":
            iptal_et(randevular)
        elif secim == "5":
            tamamla(randevular)
        elif secim == "6":
            gelir_kar(randevular)
        elif secim == "0":
            kaydet(randevular)
            break
        else:
            print("Gecersiz secim.")


if __name__ == "__main__":
    main()