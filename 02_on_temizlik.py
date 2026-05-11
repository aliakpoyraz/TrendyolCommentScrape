"""
03_on_isleme_gelismis.py
------------------------
Trendyol ham yorumlarını etiketlemeye hazır hale getirir.

Adımlar:
  1. Emoji & sembol temizliği   (kapsamlı Unicode aralıkları)
  2. URL / e-mail temizliği
  3. Tekrarlayan harf normaliz.  → "çookk iyii" → "çok iyi"
  4. Özel karakter temizliği
  5. Küçük harfe çevir
  6. Stopword filtreleme
  7. Boşluk normaliz.

Çıktı: trendyol_yorumlar_islenmis.csv
  Sütunlar: id | yorum | islenmis_yorum | duygu | puan
  duygu ve puan sütunları BOŞ bırakılır — etiketleyici doldurur.
"""

import pandas as pd
import re
import emoji

# ─── 1. VERİYİ OKU ───────────────────────────────────────────────────────────
df = pd.read_csv("trendyol_yorumlar_ham.csv", sep=";")
print(f"Ham veri: {len(df)} satır")

# ─── 2. TÜRKÇE STOPWORDS ─────────────────────────────────────────────────────
STOPWORDS_TR = {
    # Bağlaçlar
    "ve","veya","ama","fakat","lakin","ancak","oysa","oysaki","halbuki",
    "hem","ya","ya da","ile","ki","dahi","dahi","üstelik","hem de",
    # Zamirler
    "ben","sen","o","biz","siz","onlar",
    "benim","senin","onun","bizim","sizin","onların",
    "bana","sana","ona","bize","size","onlara",
    "bende","sende","onda","bizde","sizde","onlarda",
    "benden","senden","ondan","bizden","sizden","onlardan",
    "bu","şu","bunlar","şunlar","bunun","şunun",
    "hangi","kim","ne","nere","nerede","nereden","nereye",
    # Edatlar / ilgeçler
    "için","gibi","göre","kadar","karşı","rağmen","doğru","dair",
    "ile","den","dan","de","da","te","ta","e","a","in","ın","un","ün",
    "üzere","arasında","içinde","dışında","üzerinde","altında",
    "önünde","arkasında","yanında","içinden","dışarıdan",
    # Zarflar
    "çok","az","daha","en","hiç","bile","sadece","yalnızca","zaten",
    "hep","hepsi","herkes","her","herhangi","bazı","birkaç","birçok",
    "artık","ise","sanki","neredeyse","oldukça","tam","kesinlikle",
    "gerçekten","aslında","tabii","tabi","elbette","özellikle",
    "genellikle","sıklıkla","bazen","nadiren","hemen","henüz",
    "şimdi","önce","sonra","önceleri","sonradan","erken","geç",
    "böyle","öyle","şöyle","nasıl","neden","niye","niçin",
    # Soru ekleri
    "mi","mı","mu","mü","mısın","misin","musun","müsün",
    "midir","mıdır","mudur","müdür",
    # Yardımcı fiil kökleri
    "var","yok","değil","oldu","olmuş","olacak","olan","olur",
    "olmak","olmaya","olması","olmadan","oluyor","oluyordu",
    "etmek","etmiş","etti","eder","ediyor","edildi","edilmiş",
    "yapmak","yaptı","yapıyor","yapılmış","yapılan",
    "aldım","aldı","alındı","alınmış","alıyorum",
    "geldi","geliyor","gelmiş","gelen",
    # Belirteçler
    "tamam","evet","hayır","peki","işte","yani","demek","dolayı",
    "sonuç","sonucunda","böylece","dolayısıyla","çünkü",
    # Sayılar (rakamla yazılmayanlar)
    "bir","iki","üç","dört","beş","altı","yedi","sekiz","dokuz","on",
    "yüz","bin","milyon",
    # Sıfatlar (çok yaygın, anlam taşımayan)
    "büyük","küçük","yeni","eski","uzun","kısa","geniş","dar",
    # E-ticaret'te anlamsız tekrarlar
    "ürün","ürünü","ürünün","ürüne","üründe","üründen",
    "tane","adet","tane","paket","kutu","set",
    "buradan","şuradan","oradan","buraya","şuraya","oraya",
    "bunu","şunu","buna","şuna","bunda","şunda","bundan","şundan",
}

# ─── 3. TEMİZLEME FONKSİYONLARI ─────────────────────────────────────────────

def emoji_kaldir(metin: str) -> str:
    """
    emoji kütüphanesi ile tüm emojileri siler (en kapsamlı yöntem).
    Ardından özel karakter filtresi güvenlik katmanı olarak çalışır.
    """
    return emoji.replace_emoji(metin, replace=' ')

def url_email_kaldir(metin: str) -> str:
    metin = re.sub(r"http\S+|www\.\S+", " ", metin)
    metin = re.sub(r"\S+@\S+", " ", metin)
    return metin

def tekrarlayan_harf_duzelt(metin: str) -> str:
    """'çookk iyii' → 'çok iyi'"""
    # 3+ tekrarı 2'ye indir
    metin = re.sub(r"(.)\1{2,}", r"\1\1", metin)
    # 2 tekrarı teke indir (sesli ve sessiz harfler ayrı)
    metin = re.sub(r"([aeıioöuüAEIİOÖUÜ])\1+", r"\1", metin)
    metin = re.sub(r"([bcçdfgğhjklmnprsştvyzBCÇDFGĞHJKLMNPRSŞTVYZ])\1+", r"\1", metin)
    return metin

def ozel_karakter_kaldir(metin: str) -> str:
    """
    Yalnızca Türkçe harfler, rakamlar ve boşlukları bırak.
    Noktalama, tire, kesme işareti vb. tümü silinir.
    """
    metin = re.sub(r"[^a-züğışçöA-ZÜĞİŞÇÖ0-9\s]", " ", metin)
    return metin

def stopword_kaldir(metin: str) -> str:
    kelimeler = metin.split()
    return " ".join(k for k in kelimeler if k.lower() not in STOPWORDS_TR)

def bosluk_duzenle(metin: str) -> str:
    return re.sub(r"\s+", " ", metin).strip()

# ─── 4. TAM PIPELINE ─────────────────────────────────────────────────────────
def on_isle(metin: str) -> str:
    if not isinstance(metin, str) or not metin.strip():
        return ""
    metin = emoji_kaldir(metin)          # 1. emoji / sembol
    metin = url_email_kaldir(metin)      # 2. url / email
    metin = metin.lower()                # 3. küçük harf
    metin = tekrarlayan_harf_duzelt(metin)  # 4. "çookk" → "çok"
    metin = ozel_karakter_kaldir(metin)  # 5. özel karakter
    metin = stopword_kaldir(metin)       # 6. stopword
    metin = bosluk_duzenle(metin)        # 7. boşluk
    return metin

# ─── 5. UYGULA ───────────────────────────────────────────────────────────────
print("Ön işleme uygulanıyor...")
df["islenmis_yorum"] = df["yorum"].apply(on_isle)

# Çok kısa kalanları temizle
df = df[df["islenmis_yorum"].str.len() > 5].copy()
df = df.reset_index(drop=True)
df["id"] = range(1, len(df) + 1)

# Etiketleme sütunları (boş — doldurulacak)
df["duygu"] = ""   # olumlu / nötr / olumsuz
df["puan"]  = ""   # 1 / 2 / 3 / 4 / 5

# ─── 6. KONTROL ÇIKTISI ──────────────────────────────────────────────────────
print("\n--- Normalizasyon Örnekleri ---")
ornekler = [
    "Çookk güzelll bir ürünn, çok memnunn kaldım!!! 😍❤️🔥",
    "Kargo çokkk geç geldi ve paket eziilmişti... 📦😤",
    "Fiyatına göre gayet iyii bir ürün ve kalitelii ✔️⭐⭐⭐⭐⭐",
    "Ürünü 2 haftadır bekliyorum hâlâ gelmedi 😡🤬",
    "kesinliklee tavsiyee ederim 👍👍👍",
]
for ornek in ornekler:
    sonuc = on_isle(ornek)
    print(f"  Önce : {ornek}")
    print(f"  Sonra: {sonuc}")
    print()

# ─── 7. KAYDET ───────────────────────────────────────────────────────────────
CIKTI = "trendyol_yorumlar_islenmis.csv"
df[["id","islenmis_yorum"]].to_csv(
    CIKTI, sep=";", index=False, encoding="utf-8-sig"
)

print(f"✅ Kaydedildi: {CIKTI} ({len(df)} satır)")
print(f"   Sütunlar: id | islenmis_yorum")

