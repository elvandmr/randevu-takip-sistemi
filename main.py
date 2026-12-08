import json
import os
import numpy as np
import pandas as pd

DOSYA_ADI = "randevular.json"

# Hizmet ucreti ve maliyet (TL) tablosu
HIZMETLER = {
    "Masaj": {"ucret": 1200, "maliyet": 400},
    "Pilates": {"ucret": 800, "maliyet": 250},
    "Sauna": {"ucret": 600, "maliyet": 150},
    "Cilt Bakimi": {"ucret": 1500, "maliyet": 500},
}


class Kayit:
    """Temel kayit sinifi (Kalitim icin ust sinif)."""

    def __init__(self, kayit_id, tarih, saat, durum="Aktif"):
        self.kayit_id = kayit_id
        self.tarih = tarih
        self.saat = saat
        self.durum = durum


class Randevu(Kayit):
    """Kayit sinifindan turetilen randevu sinifi."""

    def __init__(self, kayit_id, musteri, tarih, saat, hizmet, durum="Aktif"):
        super().__init__(kayit_id, tarih, saat, durum)
        self.musteri = musteri
        self.hizmet = hizmet

    def sozluge_cevir(self):
        return {
            "id": self.kayit_id,
            "musteri": self.musteri,
            "tarih": self.tarih,
            "saat": self.saat,
            "hizmet": self.hizmet,
            "durum": self.durum,
        }


def verileri_yukle():
    """JSON dosyasindan randevulari okur ve Randevu nesnesi listesi dondurur."""
    if not os.path.exists(DOSYA_ADI):
        return []
    try:
        with open(DOSYA_ADI, "r", encoding="utf-8") as dosya:
            ham_veri = json.load(dosya)
        randevular = []
        for item in ham_veri:
            r = Randevu(
                kayit_id=item["id"],
                musteri=item["musteri"],
                tarih=item["tarih"],
                saat=item["saat"],
                hizmet=item["hizmet"],
                durum=item.get("durum", "Aktif"),
            )
            randevular.append(r)
        return randevular
    except (json.JSONDecodeError, KeyError, OSError) as hata:
        print(f"Dosya okuma hatasi: {hata}")
        return []


def verileri_kaydet(randevular):
    """Randevu listesini JSON dosyasina yazar."""
    try:
        veri = [r.sozluge_cevir() for r in randevular]
        with open(DOSYA_ADI, "w", encoding="utf-8") as dosya:
            json.dump(veri, dosya, ensure_ascii=False, indent=2)
    except OSError as hata:
        print(f"Dosya kaydetme hatasi: {hata}")


def yeni_id_uret(randevular):
    if not randevular:
        return 1
    return max(r.kayit_id for r in randevular) + 1


def cakisma_var_mi(randevular, tarih, saat):
    """Ayni gun ve ayni saatte Aktif randevu var mi kontrol eder."""
    for r in randevular:
        if r.tarih == tarih and r.saat == saat and r.durum == "Aktif":
            return True
    return False


def randevu_ekle(randevular):
    """Yeni randevu ekler."""
    print("\n--- Randevu Ekle ---")
    musteri = input("Musteri adi soyadi: ").strip()
    if not musteri:
        print("Hata: Musteri adi bos birakilamaz.")
        return

    tarih = input("Tarih (YYYY-AA-GG, ornek 2026-12-16): ").strip()
    saat = input("Saat (SS:DD, ornek 10:00): ").strip()

    # Basit tarih ve saat format kontrolu
    if len(tarih) != 10 or tarih[4] != "-" or tarih[7] != "-":
        print("Hata: Tarih formati YYYY-AA-GG olmalidir.")
        return
    if len(saat) != 5 or saat[2] != ":":
        print("Hata: Saat formati SS:DD olmalidir.")
        return

    print("Hizmetler:")
    hizmet_listesi = list(HIZMETLER.keys())
    for i, h in enumerate(hizmet_listesi, start=1):
        print(f"  {i}. {h} ({HIZMETLER[h]['ucret']} TL)")

    try:
        secim = int(input("Hizmet numarasi secin: "))
        if secim < 1 or secim > len(hizmet_listesi):
            print("Hata: Gecersiz hizmet numarasi.")
            return
        hizmet = hizmet_listesi[secim - 1]
    except ValueError:
        print("Hata: Lutfen sayi girin.")
        return

    if cakisma_var_mi(randevular, tarih, saat):
        print("Uyari: Bu tarih ve saatte zaten aktif bir randevu var!")
        return

    yeni = Randevu(yeni_id_uret(randevular), musteri, tarih, saat, hizmet, "Aktif")
    randevular.append(yeni)
    verileri_kaydet(randevular)
    print(f"Randevu eklendi. ID: {yeni.kayit_id}")


def randevulari_listele(randevular):
    """Tum randevulari ekranda listeler."""
    print("\n--- Tum Randevular ---")
    if not randevular:
        print("Kayitli randevu bulunamadi.")
        return
    for r in randevular:
        ucret = HIZMETLER.get(r.hizmet, {}).get("ucret", 0)
        print(
            f"ID: {r.kayit_id} | Musteri: {r.musteri} | Tarih: {r.tarih} | "
            f"Saat: {r.saat} | Hizmet: {r.hizmet} ({ucret} TL) | Durum: {r.durum}"
        )


def randevu_ara(randevular):
    """Musteri adina gore randevu arar."""
    print("\n--- Randevu Ara ---")
    aranan = input("Aranacak musteri adi: ").strip().lower()
    if not aranan:
        print("Hata: Arama metni bos olamaz.")
        return

    bulunanlar = [r for r in randevular if aranan in r.musteri.lower()]
    if not bulunanlar:
        print("Eslesen randevu bulunamadi.")
        return

    for r in bulunanlar:
        print(
            f"ID: {r.kayit_id} | Musteri: {r.musteri} | Tarih: {r.tarih} | "
            f"Saat: {r.saat} | Hizmet: {r.hizmet} | Durum: {r.durum}"
        )


def randevu_iptal_et(randevular):
    """ID'si verilen randevuyu iptal eder."""
    print("\n--- Randevu Iptal Et ---")
    try:
        rid = int(input("Iptal edilecek randevu ID: "))
    except ValueError:
        print("Hata: Gecerli bir ID (sayi) girin.")
        return

    for r in randevular:
        if r.kayit_id == rid:
            if r.durum == "Tamamlandi":
                print("Tamamlanmis randevu iptal edilemez.")
                return
            r.durum = "Iptal"
            verileri_kaydet(randevular)
            print(f"ID {rid} numarali randevu iptal edildi.")
            return

    print("Bu ID ile randevu bulunamadi.")


def randevu_tamamla(randevular):
    """ID'si verilen randevuyu tamamlandi olarak isaretler."""
    print("\n--- Randevu Tamamla ---")
    try:
        rid = int(input("Tamamlanacak randevu ID: "))
    except ValueError:
        print("Hata: Gecerli bir ID (sayi) girin.")
        return

    for r in randevular:
        if r.kayit_id == rid:
            if r.durum == "Iptal":
                print("Iptal edilmis randevu tamamlanamaz.")
                return
            r.durum = "Tamamlandi"
            verileri_kaydet(randevular)
            print(f"ID {rid} numarali randevu tamamlandi olarak isaretlendi.")
            return

    print("Bu ID ile randevu bulunamadi.")


def gelir_kar_hesapla(randevular):
    """NumPy ve Pandas kullanarak tamamlanan randevularin gelir, kar ve ortalama ucretini hesaplar."""
    print("\n--- Gelir / Kar Raporu ---")
    tamamlananlar = [r for r in randevular if r.durum == "Tamamlandi"]

    if not tamamlananlar:
        print("Henuz tamamlanmis randevu yok.")
        return

    kayit_satirlari = []
    for r in tamamlananlar:
        bilgi = HIZMETLER.get(r.hizmet, {"ucret": 0, "maliyet": 0})
        gelir = bilgi["ucret"]
        maliyet = bilgi["maliyet"]
        kar = gelir - maliyet
        kayit_satirlari.append({
            "Hizmet": r.hizmet,
            "Gelir": gelir,
            "Maliyet": maliyet,
            "Kar": kar,
        })

    # NumPy ile ortalama ucret ve toplam hesaplamalari
    ucret_dizisi = np.array([s["Gelir"] for s in kayit_satirlari], dtype=float)
    maliyet_dizisi = np.array([s["Maliyet"] for s in kayit_satirlari], dtype=float)
    kar_dizisi = np.array([s["Kar"] for s in kayit_satirlari], dtype=float)

    toplam_gelir = float(np.sum(ucret_dizisi))
    toplam_maliyet = float(np.sum(maliyet_dizisi))
    toplam_kar = float(np.sum(kar_dizisi))
    ortalama_ucret = float(np.mean(ucret_dizisi))
    kar_yuzdesi = (toplam_kar / toplam_gelir * 100) if toplam_gelir > 0 else 0.0

    # Pandas ile hizmet turlerine gore ozet
    df = pd.DataFrame(kayit_satirlari)
    ozet = df.groupby("Hizmet").agg(
        Tamamlanan_Adet=("Gelir", "count"),
        Toplam_Gelir=("Gelir", "sum"),
        Toplam_Kar=("Kar", "sum"),
    )

    print("\nHizmet Turlerine Gore Dagilim:")
    print(ozet.to_string())

    print("\nGenel Ozet:")
    print(f"Tamamlanan Randevu Sayisi : {len(tamamlananlar)}")
    print(f"Toplam Gelir               : {toplam_gelir:.2f} TL")
    print(f"Toplam Kar                 : {toplam_kar:.2f} TL")
    print(f"Kar Yuzdesi                : %{kar_yuzdesi:.2f}")
    print(f"Ortalama Hizmet Ucreti     : {ortalama_ucret:.2f} TL (NumPy)")


def menu_goster():
    print("\n=== SAGLIKLI YASAM KOMPLEKSI RANDEVU SISTEMI ===")
    print("1. Randevu Ekle")
    print("2. Randevulari Listele")
    print("3. Randevu Ara")
    print("4. Randevu Iptal Et")
    print("5. Randevu Tamamla")
    print("6. Gelir / Kar Hesapla")
    print("0. Cikis")


def main():
    randevular = verileri_yukle()
    while True:
        menu_goster()
        secim = input("Seciminiz: ").strip()
        if secim == "1":
            randevu_ekle(randevular)
        elif secim == "2":
            randevulari_listele(randevular)
        elif secim == "3":
            randevu_ara(randevular)
        elif secim == "4":
            randevu_iptal_et(randevular)
        elif secim == "5":
            randevu_tamamla(randevular)
        elif secim == "6":
            gelir_kar_hesapla(randevular)
        elif secim == "0":
            verileri_kaydet(randevular)
            print("Programdan cikiliyor. Iyi gunler!")
            break
        else:
            print("Hata: Gecersiz secim, lutfen 0-6 arasinda bir deger girin.")


if __name__ == "__main__":
    main()