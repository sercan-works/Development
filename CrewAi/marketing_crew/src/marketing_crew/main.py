"""
main.py
-------
Otonom Pazarlama Crew'unu çalıştıran giriş noktası.

Akış:
  1. .env yüklenir.
  2. Kullanıcıdan / sabitten ürün, sektör, hedef kitle bilgisi alınır.
  3. CrewAI sırasıyla şu adımları işletir:
     - Rakip Analizi (market_analyst)
     - Instagram Gönderi Üretimi (social_media_copywriter)
        --> Bu görev biter bitmez CrewAI terminalden human_input ister.
            * ENTER veya "Y" => içerik onaylanır, sıradaki göreve geçilir.
            * Serbest metin   => geri bildirim olarak işlenir, ajan içeriği
              revize eder.
            * "N" / "no"      => kullanıcı reddini geri bildirim olarak iletir.
     - Yayın (marketing_strategist) -> Instagram Tool'u tetiklenir.

Kullanım:
    $ pip install -e .
    $ run_crew
"""

from __future__ import annotations

import os
import sys
from datetime import datetime

from dotenv import load_dotenv

# .env'i her şeyden önce yükle (LLM ve Meta anahtarları için).
load_dotenv()

from marketing_crew.crew import MarketingCrew  # noqa: E402


def _default_inputs() -> dict:
    """Crew'a iletilecek değişkenler. agents.yaml/tasks.yaml içindeki
    {product_name}, {topic}, {target_audience} yer tutucularını doldurur."""
    return {
        "product_name": "FitTrackr",
        "topic": "Mobil fitness ve sağlık takip uygulamaları",
        "target_audience": "18-35 yaş arası, şehirde yaşayan, haftada en az "
                           "2-3 kez spor yapan Türkçe konuşan kullanıcılar",
        "current_date": datetime.now().strftime("%Y-%m-%d"),
    }


def _validate_env() -> None:
    """Gerekli ortam değişkenlerini kontrol et, eksikse uyar."""
    required = ["OPENAI_API_KEY"]
    missing = [k for k in required if not os.getenv(k)]
    if missing:
        print(
            f"[UYARI] Eksik ortam değişkeni: {', '.join(missing)}. "
            "Lütfen .env dosyasını doldurun.",
            file=sys.stderr,
        )
        sys.exit(1)

    if not os.getenv("META_ACCESS_TOKEN") or not os.getenv(
        "META_INSTAGRAM_BUSINESS_ACCOUNT_ID"
    ):
        print(
            "[BILGI] Meta API anahtarları eksik. Yayın görevi çağrıldığında "
            "araç hata döndürecek; analiz ve içerik üretimi çalışmaya devam "
            "edecek.",
        )


def run() -> None:
    """Crew'u sıralı (sequential) modda başlatır."""
    _validate_env()
    inputs = _default_inputs()

    print("=" * 70)
    print(" OTONOM PAZARLAMA CREW'U BAŞLATILIYOR ")
    print("=" * 70)
    print(f"  Ürün       : {inputs['product_name']}")
    print(f"  Sektör     : {inputs['topic']}")
    print(f"  Hedef Kitle: {inputs['target_audience']}")
    print(f"  Tarih      : {inputs['current_date']}")
    print("=" * 70)
    print(
        "  NOT: Sosyal medya metni üretildikten sonra terminal sizden onay\n"
        "       isteyecek. ENTER/Y ile onaylayın; metni değiştirmek için\n"
        "       geri bildiriminizi yazıp ENTER'a basın.\n"
    )

    result = MarketingCrew().crew().kickoff(inputs=inputs)

    print("\n" + "=" * 70)
    print(" CREW TAMAMLANDI - NIHAI ÇIKTI ")
    print("=" * 70)
    print(result)


def train() -> None:
    """`crewai train` benzeri - belirtilen sayıda iterasyonla eğitim çalıştırır.

    Kullanım: python -m marketing_crew.main train <iterations> <output_file>
    """
    if len(sys.argv) < 4:
        print("Kullanım: train <iterations:int> <output_file:str>")
        sys.exit(1)

    iterations = int(sys.argv[2])
    filename = sys.argv[3]
    inputs = _default_inputs()

    try:
        MarketingCrew().crew().train(
            n_iterations=iterations,
            filename=filename,
            inputs=inputs,
        )
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(f"Eğitim sırasında hata: {exc}") from exc


def replay() -> None:
    """Önceki bir çalıştırmadaki belirli bir task ID'sinden itibaren tekrarlar."""
    if len(sys.argv) < 3:
        print("Kullanım: replay <task_id:str>")
        sys.exit(1)

    task_id = sys.argv[2]
    try:
        MarketingCrew().crew().replay(task_id=task_id)
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(f"Replay sırasında hata: {exc}") from exc


if __name__ == "__main__":
    run()
