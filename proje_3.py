import string
import os

TURKCE_UPPER = str.maketrans(
    "abcçdefgğhıijklmnoöprsştuüvyz",
    "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ"
)
TURKCE_LOWER = str.maketrans(
    "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ",
    "abcçdefgğhıijklmnoöprsştuüvyz"
)

def turkce_upper(s):
    return s.translate(TURKCE_UPPER)

def turkce_lower(s):
    return s.translate(TURKCE_LOWER)


TURKCE_ALFABE_SIRASI = "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ"
HARF_ONCELIK = {harf: indeks for indeks, harf in enumerate(TURKCE_ALFABE_SIRASI)}

def turkce_sirala_anahtari(kelime):
    """Kelimenin harflerini Türkçe alfabe önceliğine göre kıyaslama listesine çevirir."""
    buyuk_kelime = turkce_upper(kelime)
    return [HARF_ONCELIK.get(c, ord(c) + 1000) for c in buyuk_kelime]


class KelimeDugumu:
    """Tek bir kelimeyi ve o kelimenin frekansını tutan düğüm yapısı"""
    def __init__(self, kelime):
        self.kelime = kelime.strip()
        self.frekans = 1

    def ustun_oncelikli_mi(self, diger_dugum):
        """
        Ödev isterlerine göre iki düğümü kıyaslayan kritik fonksiyon.
        True dönmesi, bu düğümün Heap ağacında daha YUKARIDA (köke yakın) olması gerektiği anlamına gelir.
        """
        
        self_ilk_harf = turkce_upper(self.kelime[0])
        diger_ilk_harf = turkce_upper(diger_dugum.kelime[0])
        
        self_harf_oncelik = HARF_ONCELIK.get(self_ilk_harf, ord(self_ilk_harf) + 1000)
        diger_harf_oncelik = HARF_ONCELIK.get(diger_ilk_harf, ord(diger_ilk_harf) + 1000)
        
        
        if self_harf_oncelik < diger_harf_oncelik:
            return True
        elif self_harf_oncelik > diger_harf_oncelik:
            return False
        
        
        if self.frekans > diger_dugum.frekans:
            return True
        elif self.frekans < diger_dugum.frekans:
            return False
            
        
        return turkce_sirala_anahtari(self.kelime) < turkce_sirala_anahtari(diger_dugum.kelime)



class KelimeHeap:
    """Ödevde istenen 2 ayrı anahtara göre dinamik güncellenen tekil Heap yapısı"""
    def __init__(self):
        self.yigin = []
        
        self.kelime_indeks_haritasi = {}

    def ekle_veya_guncelle(self, kelime):
        """Dosyadan okunan her bir kelime için heap yapısını günceller veya ekler."""
        anahtar = turkce_lower(kelime)
        
        
        if anahtar in self.kelime_indeks_haritasi:
            idx = self.kelime_indeks_haritasi[anahtar]
            self.yigin[idx].frekans += 1
            
            self._yukari_yiginla(idx)
            self._asagi_yiginla(idx)
        else:
            
            yeni_dugum = KelimeDugumu(kelime)
            self.yigin.append(yeni_dugum)
            idx = len(self.yigin) - 1
            self.kelime_indeks_haritasi[anahtar] = idx
            self._yukari_yiginla(idx)

    def koku_cikar(self):
        """Sıralı çıktı için en üstteki (en öncelikli) elemanı heap'ten söker."""
        if not self.yigin:
            return None
            
        kok = self.yigin[0]
        del self.kelime_indeks_haritasi[turkce_lower(kok.kelime)]
        
        if len(self.yigin) == 1:
            self.yigin.pop()
        else:
            
            self.yigin[0] = self.yigin.pop()
            self.kelime_indeks_haritasi[turkce_lower(self.yigin[0].kelime)] = 0
            self._asagi_yiginla(0)
            
        return kok

    def _yukari_yiginla(self, indeks):
        while indeks > 0:
            ebeveyn = (indeks - 1) // 2
            if self.yigin[indeks].ustun_oncelikli_mi(self.yigin[ebeveyn]):
                self._yer_degistir(indeks, ebeveyn)
                indeks = ebeveyn
            else:
                break

    def _asagi_yiginla(self, indeks):
        uzunluk = len(self.yigin)
        while True:
            en_oncelikli = indeks
            sol = 2 * indeks + 1
            sag = 2 * indeks + 2
            
            if sol < uzunluk and self.yigin[sol].ustun_oncelikli_mi(self.yigin[en_oncelikli]):
                en_oncelikli = sol
            if sag < uzunluk and self.yigin[sag].ustun_oncelikli_mi(self.yigin[en_oncelikli]):
                en_oncelikli = sag
                
            if en_oncelikli != indeks:
                self._yer_degistir(indeks, en_oncelikli)
                indeks = en_oncelikli
            else:
                break

    def _yer_degistir(self, i, j):
        self.kelime_indeks_haritasi[turkce_lower(self.yigin[i].kelime)] = j
        self.kelime_indeks_haritasi[turkce_lower(self.yigin[j].kelime)] = i
        self.yigin[i], self.yigin[j] = self.yigin[j], self.yigin[i]

    def bos_mu(self):
        return len(self.yigin) == 0


def metni_temizle_ve_ayristir(dosya_yolu):
    if not os.path.exists(dosya_yolu):
        print(f"Hata: '{dosya_yolu}' dosyası bulunamadı.")
        return []

    
    tum_noktalama = string.punctuation + '\u201c\u201d\u2018\u2019\u2026\u2013\u2014'
    kelimeler = []
    
    with open(dosya_yolu, 'r', encoding='utf-8') as dosya:
        for satir in dosya:
            
            temiz_satir = satir.translate(str.maketrans(tum_noktalama, ' ' * len(tum_noktalama)))
            for kelime in temiz_satir.split():
                if kelime:
                    kelimeler.append(kelime)
    return kelimeler


def ana_fonksiyon():
    print("TXT KELİME HEAP PROGRAMI :\n")
    dosya_yolu = input("Lütfen analiz edilecek .txt dosyasının yolunu giriniz: ").strip()

    kelimeler = metni_temizle_ve_ayristir(dosya_yolu)
    if not kelimeler:
        print("İşlenecek geçerli bir kelime bulunamadı.")
        return

    
    heap_yapisi = KelimeHeap()
    
    
    for kelime in kelimeler:
        heap_yapisi.ekle_veya_guncelle(kelime)

    print("\n--- SIRALANMIŞ KELİME LİSTESİ ÇIKTISI ---")
    print(f"{'Kelime':<20} | {'Frekans':<8}")
    print("-" * 32)

    while not heap_yapisi.bos_mu():
        dugum = heap_yapisi.koku_cikar()
        print(f"{dugum.kelime:<20} | {dugum.frekans:<8}")


if __name__ == "__main__":
    ana_fonksiyon()