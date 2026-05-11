"""
01_veri_seti_olustur.py
-----------------------
Trendyol ürün yorum sayfalarından ham yorum metinlerini çeker.
Etiketleme (olumlu/olumsuz) bu scriptte YOK — ayrı bir adımda yapılacak.

Kullanım:
    python 01_veri_seti_olustur.py
    python 01_veri_seti_olustur.py --gorunum   # tarayıcıyı görünür aç
"""

import time, re, argparse, sys, random
import pandas as pd
from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

# ─── AYARLAR ──────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser()
parser.add_argument("--gorunum", action="store_true", help="Tarayıcıyı görünür aç")
args = parser.parse_args()

HEDEF_YORUM = 100_000
SAYFA_BEKLE = 4.0
CIKTI       = "trendyol_yorumlar_ham.csv"
TRENDYOL    = "https://www.trendyol.com"

# ─── KATEGORİ SAYFALARI ───────────────────────────────────────────────────────
KATEGORILER = [
    # Akıllı Telefon
    f"{TRENDYOL}/sr?wc=103108&pi=1",
    f"{TRENDYOL}/sr?wc=103108&pi=2",
    f"{TRENDYOL}/sr?wc=103108&pi=3",
    f"{TRENDYOL}/sr?wc=103108&pi=4",
    f"{TRENDYOL}/sr?wc=103108&pi=5",
    # Dizüstü Bilgisayar
    f"{TRENDYOL}/sr?wc=104410&pi=1",
    f"{TRENDYOL}/sr?wc=104410&pi=2",
    f"{TRENDYOL}/sr?wc=104410&pi=3",
    f"{TRENDYOL}/sr?wc=104410&pi=4",
    # TV
    f"{TRENDYOL}/sr?wc=104064&pi=1",
    f"{TRENDYOL}/sr?wc=104064&pi=2",
    f"{TRENDYOL}/sr?wc=104064&pi=3",
    # Tablet
    f"{TRENDYOL}/sr?wc=104431&pi=1",
    f"{TRENDYOL}/sr?wc=104431&pi=2",
    f"{TRENDYOL}/sr?wc=104431&pi=3",
    # Küçük Ev Aletleri
    f"{TRENDYOL}/sr?wc=104451&pi=1",
    f"{TRENDYOL}/sr?wc=104451&pi=2",
    f"{TRENDYOL}/sr?wc=104451&pi=3",
    f"{TRENDYOL}/sr?wc=104451&pi=4",
    # Beyaz Eşya
    f"{TRENDYOL}/sr?wc=104396&pi=1",
    f"{TRENDYOL}/sr?wc=104396&pi=2",
    f"{TRENDYOL}/sr?wc=104396&pi=3",
    # Kadın Giyim
    f"{TRENDYOL}/sr?wc=104368&pi=1",
    f"{TRENDYOL}/sr?wc=104368&pi=2",
    f"{TRENDYOL}/sr?wc=104368&pi=3",
    f"{TRENDYOL}/sr?wc=104368&pi=4",
    f"{TRENDYOL}/sr?wc=104368&pi=5",
    # Erkek Giyim
    f"{TRENDYOL}/sr?wc=104367&pi=1",
    f"{TRENDYOL}/sr?wc=104367&pi=2",
    f"{TRENDYOL}/sr?wc=104367&pi=3",
    f"{TRENDYOL}/sr?wc=104367&pi=4",
    # Kadın Ayakkabı
    f"{TRENDYOL}/sr?wc=104851&pi=1",
    f"{TRENDYOL}/sr?wc=104851&pi=2",
    f"{TRENDYOL}/sr?wc=104851&pi=3",
    # Erkek Ayakkabı
    f"{TRENDYOL}/sr?wc=104850&pi=1",
    f"{TRENDYOL}/sr?wc=104850&pi=2",
    f"{TRENDYOL}/sr?wc=104850&pi=3",
    # Spor Ayakkabı
    f"{TRENDYOL}/sr?wc=104861&pi=1",
    f"{TRENDYOL}/sr?wc=104861&pi=2",
    # Çanta
    f"{TRENDYOL}/sr?wc=104855&pi=1",
    f"{TRENDYOL}/sr?wc=104855&pi=2",
    f"{TRENDYOL}/sr?wc=104855&pi=3",
    # Çocuk Giyim
    f"{TRENDYOL}/sr?wc=104870&pi=1",
    f"{TRENDYOL}/sr?wc=104870&pi=2",
    f"{TRENDYOL}/sr?wc=104870&pi=3",
    # Bebek
    f"{TRENDYOL}/sr?wc=104882&pi=1",
    f"{TRENDYOL}/sr?wc=104882&pi=2",
    # Oyuncak
    f"{TRENDYOL}/sr?wc=104895&pi=1",
    f"{TRENDYOL}/sr?wc=104895&pi=2",
    f"{TRENDYOL}/sr?wc=104895&pi=3",
    # Kozmetik
    f"{TRENDYOL}/sr?wc=104741&pi=1",
    f"{TRENDYOL}/sr?wc=104741&pi=2",
    f"{TRENDYOL}/sr?wc=104741&pi=3",
    f"{TRENDYOL}/sr?wc=104741&pi=4",
    # Parfüm
    f"{TRENDYOL}/sr?wc=104712&pi=1",
    f"{TRENDYOL}/sr?wc=104712&pi=2",
    # Makyaj
    f"{TRENDYOL}/sr?wc=104700&pi=1",
    f"{TRENDYOL}/sr?wc=104700&pi=2",
    f"{TRENDYOL}/sr?wc=104700&pi=3",
    # Cilt Bakımı
    f"{TRENDYOL}/sr?wc=104720&pi=1",
    f"{TRENDYOL}/sr?wc=104720&pi=2",
    # Saç Bakım
    f"{TRENDYOL}/sr?wc=104714&pi=1",
    f"{TRENDYOL}/sr?wc=104714&pi=2",
    # Spor & Outdoor
    f"{TRENDYOL}/sr?wc=104843&pi=1",
    f"{TRENDYOL}/sr?wc=104843&pi=2",
    f"{TRENDYOL}/sr?wc=104843&pi=3",
    f"{TRENDYOL}/sr?wc=104843&pi=4",
    # Ev & Yaşam
    f"{TRENDYOL}/sr?wc=104901&pi=1",
    f"{TRENDYOL}/sr?wc=104901&pi=2",
    f"{TRENDYOL}/sr?wc=104901&pi=3",
    f"{TRENDYOL}/sr?wc=104901&pi=4",
    f"{TRENDYOL}/sr?wc=104901&pi=5",
    # Mobilya
    f"{TRENDYOL}/sr?wc=104931&pi=1",
    f"{TRENDYOL}/sr?wc=104931&pi=2",
    f"{TRENDYOL}/sr?wc=104931&pi=3",
    # Züccaciye
    f"{TRENDYOL}/sr?wc=104916&pi=1",
    f"{TRENDYOL}/sr?wc=104916&pi=2",
    f"{TRENDYOL}/sr?wc=104916&pi=3",
    # Aydınlatma
    f"{TRENDYOL}/sr?wc=104903&pi=1",
    f"{TRENDYOL}/sr?wc=104903&pi=2",
    # Bahçe
    f"{TRENDYOL}/sr?wc=104808&pi=1",
    f"{TRENDYOL}/sr?wc=104808&pi=2",
    # Temizlik
    f"{TRENDYOL}/sr?wc=104780&pi=1",
    f"{TRENDYOL}/sr?wc=104780&pi=2",
    # Saat
    f"{TRENDYOL}/sr?wc=104140&pi=1",
    f"{TRENDYOL}/sr?wc=104140&pi=2",
    f"{TRENDYOL}/sr?wc=104140&pi=3",
    # Takı & Aksesuar
    f"{TRENDYOL}/sr?wc=104130&pi=1",
    f"{TRENDYOL}/sr?wc=104130&pi=2",
    # Kitap
    f"{TRENDYOL}/sr?wc=104892&pi=1",
    f"{TRENDYOL}/sr?wc=104892&pi=2",
    f"{TRENDYOL}/sr?wc=104892&pi=3",
    f"{TRENDYOL}/sr?wc=104892&pi=4",
    f"{TRENDYOL}/sr?wc=104892&pi=5",
    # Oto Aksesuar
    f"{TRENDYOL}/sr?wc=104830&pi=1",
    f"{TRENDYOL}/sr?wc=104830&pi=2",
    # Ofis & Kırtasiye
    f"{TRENDYOL}/sr?wc=104760&pi=1",
    f"{TRENDYOL}/sr?wc=104760&pi=2",
]

# ─── GÜRÜLTÜ FİLTRESİ ────────────────────────────────────────────────────────
GEREKSIZ = [
    "satıcısından alındı", "yorum yayınlama kriterleri", "yorum yayınla",
    "değerlendirme yap", "tüm yorumları gör", "yorum yapılmamış",
    "henüz yorum yok", "alışverişinizi değerlendirin", "faydalı buldunuz mu",
    "bu yorumu bildirin", "görsel ekle", "soru sor", "satıcıya sor",
    "trendyol", "anasayfa", "sepete ekle", "favorilere ekle",
    "ürün ve satıcı değerlendirmeleri", "ürün değerlendirmeleri",
    "mevzuat kapsamında", "hukuka aykırı", "çağrı merkezimiz",
    "sipariş iptali", "cayma hakkı", "hesabım", "siparişlerim",
    "tıbbi öneri", "sağlık beyanı",
    "tanımlama bilgileri", "çerezleri", "cookie", "kvkk", "gdpr",
    "reklam ortakları", "tarayıcınızı", "üçüncü taraf sağlayıcı",
    "kişi inceledi", "en düşük fiyat",
    "ayakkabı & çanta", "saat & aksesuar", "ev & yaşam",
    "spor & outdoor", "kozmetik & kişisel", "anne & bebek", "kitap & müzik",
]

def gercek_yorum_mu(metin: str) -> bool:
    m = metin.strip().lower()
    if len(m) < 15 or len(m) > 600:
        return False
    if any(ifade in m for ifade in GEREKSIZ):
        return False
    if re.fullmatch(r"[\d\s\W]+", m):
        return False
    if len(re.findall(r"[a-züğışçöA-ZÜĞİŞÇÖ]", metin)) < 3:
        return False
    return True

# ─── TARAYICI ─────────────────────────────────────────────────────────────────
def tarayici_ac(gorunum=False):
    opts = Options()
    if not gorunum:
        opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_argument("--window-size=1920,1080")
    opts.add_argument("--lang=tr-TR,tr")
    opts.add_argument("--ignore-certificate-errors")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    opts.add_argument(
        "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
    svc    = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=svc, options=opts)
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"}
    )
    return driver

# ─── ÜRÜN URL'LERİ ────────────────────────────────────────────────────────────
def url_topla(driver, kat_url):
    driver.get(kat_url)
    time.sleep(SAYFA_BEKLE)
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight * 0.6)")
    time.sleep(1.5)
    soup = BeautifulSoup(driver.page_source, "html.parser")
    urls = []
    for a in soup.find_all("a", href=re.compile(r"-p-\d+")):
        m = re.search(r"(/[^?#]+-p-\d+)", a.get("href", ""))
        if m:
            full = TRENDYOL + m.group(1)
            if full not in urls:
                urls.append(full)
    return urls

# ─── YORUM ÇEK ────────────────────────────────────────────────────────────────
SELECTORS = [
    "div.pr-rnr-com-w",
    "div.ry-con",
    "div[class*='comment']",
    "div[class*='review']",
    "li.comment",
]

def yorumlari_cek(driver, urun_url):
    yorumlar = []
    driver.get(urun_url.rstrip("/") + "/yorumlar")
    time.sleep(SAYFA_BEKLE + random.uniform(1, 2))

    # Aktif selector'ı bul
    aktif_sel = None
    for sel in SELECTORS:
        try:
            if driver.find_elements(By.CSS_SELECTOR, sel):
                aktif_sel = sel
                break
        except Exception:
            continue

    def sayfadan_cek():
        # Sayfayı kaydır
        for pct in [0.3, 0.6, 0.9]:
            driver.execute_script(
                f"window.scrollTo(0, document.body.scrollHeight * {pct})")
            time.sleep(0.7)

        # "Devamını Oku" butonlarını tıkla
        try:
            butonlar = driver.find_elements(
                By.XPATH,
                "//*[self::button or self::span or self::a]"
                "[contains(translate(normalize-space(.),'DEVAMINUOK','devamınuok'),'devamını')]"
            )
            for btn in butonlar:
                try:
                    driver.execute_script("arguments[0].click();", btn)
                    time.sleep(0.2)
                except Exception:
                    pass
        except Exception:
            pass

        elemanlar = driver.find_elements(By.CSS_SELECTOR, aktif_sel) if aktif_sel else []
        yeni = []
        for el in elemanlar:
            try:
                metin = ""
                for text_sel in ["p", "span.pr-rnr-com-text",
                                  "[class*='comment-text']",
                                  "[class*='review-text']",
                                  "[class*='ry-tx']"]:
                    try:
                        p_el = el.find_element(By.CSS_SELECTOR, text_sel)
                        metin = p_el.text.strip()
                        if len(metin) > 10:
                            break
                    except Exception:
                        continue
                if not metin:
                    metin = el.text.strip()
                if gercek_yorum_mu(metin):
                    yeni.append(metin)
            except Exception:
                continue
        return yeni

    # Sayfa döngüsü (max 10 sayfa)
    SONRAKI_SEL = [
        "a[aria-label*='Sonraki']", "a[aria-label*='sonraki']",
        "li.ry-pagination-next a", "a.ry-pagination-btn.ry-next",
        "[class*='pagination-next']:not([disabled])",
    ]
    for sayfa_no in range(1, 11):
        yeni = sayfadan_cek()
        yorumlar.extend(yeni)
        print(f"    📄 Sayfa {sayfa_no}: +{len(yeni)} | Toplam: {len(yorumlar)}")

        sonraki = None
        for sel in SONRAKI_SEL:
            try:
                btn = driver.find_element(By.CSS_SELECTOR, sel)
                if btn.is_displayed() and btn.is_enabled():
                    sonraki = btn
                    break
            except Exception:
                continue

        if sonraki is None:
            break
        try:
            driver.execute_script("arguments[0].scrollIntoView(true);", sonraki)
            time.sleep(0.4)
            driver.execute_script("arguments[0].click();", sonraki)
            time.sleep(SAYFA_BEKLE + random.uniform(0.5, 1.5))
        except Exception:
            break

    # BS4 fallback
    if not yorumlar:
        soup = BeautifulSoup(driver.page_source, "html.parser")
        for p in soup.find_all("p"):
            txt = p.get_text(strip=True)
            if gercek_yorum_mu(txt):
                yorumlar.append(txt)

    return yorumlar

# ─── ANA PROGRAM ──────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  🕷️  Trendyol Ham Yorum Scraper")
    print(f"  Hedef: {HEDEF_YORUM} yorum | Mod: {'Görünür' if args.gorunum else 'Headless'}")
    print("=" * 60)

    driver       = tarayici_ac(gorunum=args.gorunum)
    tum_yorumlar = []
    urun_seti    = set()

    try:
        # 1) URL topla
        print("\n📋 Ürün URL'leri toplanıyor...")
        for kat_url in KATEGORILER:
            yeni = url_topla(driver, kat_url)
            urun_seti.update(yeni)
            print(f"  → {len(yeni)} URL | Toplam: {len(urun_seti)}")
            if len(urun_seti) >= 3000:
                break
            time.sleep(random.uniform(1, 2))

        print(f"\n✅ {len(urun_seti)} benzersiz ürün URL'si\n")

        # 2) Yorumları çek
        for i, url in enumerate(list(urun_seti), 1):
            if len(tum_yorumlar) >= HEDEF_YORUM:
                print(f"\n🎯 Hedef ({HEDEF_YORUM}) tamamlandı!")
                break

            pid = re.search(r"-p-(\d+)", url)
            pid = pid.group(1) if pid else "?"
            print(f"[{i}/{len(urun_seti)}] ID: {pid} | {url[26:70]}...")

            yeni = yorumlari_cek(driver, url)
            tum_yorumlar.extend(yeni)
            print(f"  Bu üründen: {len(yeni)} | Toplam: {len(tum_yorumlar)}")
            time.sleep(random.uniform(1.5, 3))

    except KeyboardInterrupt:
        print("\n⚠️  Durduruldu — toplanan veriler kaydediliyor...")
    finally:
        try:
            driver.quit()
        except Exception:
            pass
        print("\n🔒 Tarayıcı kapatıldı.")

        if not tum_yorumlar:
            print("❌ Hiç yorum toplanamadı.")
            sys.exit(1)

        # Kaydet
        df = pd.DataFrame({"yorum": tum_yorumlar})
        df = df[df["yorum"].str.len() > 10].drop_duplicates()
        df = df.reset_index(drop=True)
        df.insert(0, "id", range(1, len(df) + 1))
        df = df.head(HEDEF_YORUM)
        df.to_csv(CIKTI, sep=";", index=False, encoding="utf-8-sig")

        print(f"\n✅ Kaydedildi: {CIKTI} ({len(df)} yorum)")
        print(f"   Sütunlar: id, yorum")
        print(f"   Etiketleme ayrı aşamada yapılacak.")

if __name__ == "__main__":
    main()