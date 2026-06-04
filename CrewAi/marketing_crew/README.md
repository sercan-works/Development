# Otonom Pazarlama Crew'u (CrewAI)

Mobil uygulamanızın **rakip analizi → Instagram içerik üretimi → onay → yayın**
adımlarını uçtan uca otomatikleştiren, üç ajanlı bir CrewAI projesi.

## Klasör Yapısı

```
marketing_crew/
├── .env                    # API anahtarlarınız (commit etmeyin)
├── .env.example            # Yer tutucu örnek
├── .gitignore
├── pyproject.toml          # Bağımlılıklar + entry points
├── README.md
└── src/
    └── marketing_crew/
        ├── __init__.py
        ├── main.py         # `run_crew` komutunun giriş noktası
        ├── crew.py         # @CrewBase sınıfı (ajan/görev/crew tanımları)
        ├── config/
        │   ├── agents.yaml # 3 ajan: analist, copywriter, stratejist
        │   └── tasks.yaml  # 3 görev: analiz, üretim (HITL), yayın
        └── tools/
            ├── __init__.py
            └── instagram_tool.py  # Meta Graph API custom tool
```

## Kurulum

```bash
cd marketing_crew

# 1) Sanal ortam
python -m venv .venv
source .venv/bin/activate

# 2) Paketi editable modda kur
pip install -e .

# 3) .env dosyanızı doldurun
cp .env.example .env   # sonra kendi anahtarlarınızı yazın
```

## Çalıştırma

```bash
run_crew
```

Akış:

1. **market_analyst** rakip analizi raporunu üretir.
2. **social_media_copywriter** Instagram gönderisini hazırlar.
3. Sistem **DURUR** ve terminalde sizden onay ister:
   - Boş bırakıp ENTER ya da `Y` → içerik aynen kabul edilir.
   - Serbest metin yazarsanız → ajan geri bildiriminize göre içeriği revize eder.
   - `N` veya `no` → reddiniz geri bildirim olarak iletilir.
4. **marketing_strategist** onaylanan içeriği `publish_instagram_post`
   aracıyla Meta Graph API üzerinden yayınlar.

## Meta API Hazırlığı

`publish_instagram_post` aracının çalışması için:

- Instagram hesabınız **Business / Creator** olmalı.
- Bir Facebook Sayfası'na bağlı olmalı.
- Access Token şu izinlere sahip olmalı:
  `instagram_basic`, `instagram_content_publish`, `pages_show_list`,
  `pages_read_engagement`.
- `META_INSTAGRAM_BUSINESS_ACCOUNT_ID` numerik IG hesap kimliğiniz olmalı
  (Facebook Sayfa ID'si **değil**).

Dokümantasyon:
<https://developers.facebook.com/docs/instagram-api/guides/content-publishing>

## Notlar

- Görsel (`image_url`) herkese açık bir HTTPS URL olmalı; Meta görseli kendi
  sunucusundan indirir.
- Test için Meta API anahtarlarını boş bırakırsanız analiz + içerik üretimi
  çalışır, yayın adımı kontrollü bir hata mesajı döndürür.
