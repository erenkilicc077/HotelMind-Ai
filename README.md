# HotelMind AI

**Otel rezervasyonlarında açıklanabilir iptal riski tahmini.**

HotelMind AI, geçmiş otel rezervasyonlarından öğrenerek yeni bir rezervasyonun iptal edilme olasılığını tahmin eden ve bu tahmini **neden** verdiğini açıklayan bir makine öğrenmesi uygulamasıdır. Akdeniz Üniversitesi Yönetim Bilişim Sistemleri bölümünde **Eren Kılıç** tarafından bitirme projesi olarak geliştirilmiştir.

Proje; dört farklı algoritmayı aynı veri üzerinde karşılaştırır, en iyisini seçer ve her tahmini SHAP yöntemiyle alan alan açıklar. Sonuçlar Türkçe, etkileşimli bir web panelinde gösterilir.

![Rezervasyon analizi ekranı](hotelmind-ai/docs/screenshots/analiz.png)

---

## Ne işe yarar?

Otellerde son dakika iptalleri boş oda ve gelir kaybı demektir. HotelMind, bir rezervasyonun bilgilerine (otel türü, kaç gün önceden yapıldığı, kalış süresi, misafir sayısı, depozito türü, fiyat vb.) bakarak:

- **İptal olasılığını** yüzde olarak hesaplar,
- Rezervasyonu **Düşük / Orta / Yüksek risk** olarak sınıflandırır,
- Tahmini en çok hangi bilgilerin **artırdığını veya azalttığını** gösterir.

> Bu bir **analiz ve araştırma** uygulamasıdır. Rezervasyon oluşturmaz, bir otel yönetim sistemine (PMS) veri yazmaz.

## Özellikler

- **Rezervasyon analizi:** 17 alanlı doğrulamalı form ve üç hazır senaryo (yaz tatili, şehir ziyareti, kurumsal seyahat).
- **Açıklanabilir tahmin:** TreeSHAP ile her alanın tahmine katkısı; kategorik alanlar tek bir satırda toplanır.
- **Model laboratuvarı:** Logistic Regression, Random Forest, XGBoost ve yapay sinir ağının (MLP) karşılaştırması; ROC eğrisi, kalibrasyon grafiği ve karışıklık matrisi.
- **Genel bakış:** Aylara göre rezervasyon ve iptal grafikleri, otel türlerine göre dağılım.
- **Toplu analiz:** Tek seferde 500 rezervasyona kadar CSV yükleme ve sonuçları CSV olarak indirme.
- **Analiz geçmişi:** Yapılan analizler tarayıcıda saklanır, tekrar forma yüklenebilir.
- **İki çalışma modu:** Python API'ye bağlı ya da tamamen tarayıcıda. İki mod aynı modeli kullanır ve aynı sonucu verir (fark < 0,000001, otomatik testle doğrulanır).

## Ekran görüntüleri

| Genel bakış | Model laboratuvarı |
|---|---|
| ![Genel bakış](hotelmind-ai/docs/screenshots/genel-bakis.png) | ![Model laboratuvarı](hotelmind-ai/docs/screenshots/model-laboratuvari.png) |

## Hızlı başlangıç (Windows)

1. Depoyu indirin (**Code → Download ZIP**) ve yeni bir klasöre çıkarın.
2. `hotelmind-ai` klasörüne girip **`RUN_HOTELMIND.cmd`** dosyasına çift tıklayın.
3. İlk açılışta gerekli paketler kurulur (internet gerekir). Panel tarayıcıda kendiliğinden açılır.
4. Terminal penceresini açık tutun; kapatmak için **Ctrl+C**.

Gereksinim: **Python 3.12**. Eğitilmiş model ve veri seti depoda hazır olduğu için yeniden eğitim gerekmez.

### Elle kurulum (Windows / Linux / macOS)

```bash
cd hotelmind-ai
python3.12 -m venv .venv
# Windows: .\.venv\Scripts\python.exe   ·   Linux/macOS: .venv/bin/python
.venv/bin/python -m pip install -r requirements-tested.txt
.venv/bin/python -m pip install -e ".[dev]" -c requirements-tested.txt
.venv/bin/python -m hotelmind.launcher
```

Port 8000 doluysa başlatıcı 8001–8010 arasında boş bir port seçer.

## Nasıl çalışır?

1. **Veri:** Portekiz'deki bir şehir oteli ve bir tatil otelinin 2015–2017 arası **119.390** rezervasyonu ([Antonio, de Almeida & Nunes, 2019](https://doi.org/10.1016/j.dib.2018.11.126)). Misafiri, gecesi olmayan veya fiyatı negatif olan 826 satır elenir; **118.564** geçerli kayıt kalır.
2. **Bölünme:** Veri geliş tarihine göre sıralanır ve yaklaşık %70 eğitim / %15 doğrulama / %15 test olarak ayrılır. Aynı gün iki bölüme bölünmez; model geçmişten öğrenip gelecekte test edilir.
3. **Model seçimi:** Dört algoritma eğitim verisinde eğitilir, **doğrulama** döneminde Average Precision (AP) ile karşılaştırılır. Kazanan model eğitim + doğrulama verisiyle yeniden eğitilir.
4. **Test:** Seçilen model, seçim sürecinde hiç kullanılmamış **test** döneminde bir kez değerlendirilir.
5. **Açıklama:** Her tahmin için SHAP katkıları hesaplanır. Rezervasyon sonrası oluşan bilgiler (rezervasyon durumu, atanan oda, değişiklik sayısı) sızıntıyı önlemek için modele **verilmez**.

## Sonuçlar

**Doğrulama dönemi karşılaştırması**

| Model | AP ↑ | ROC-AUC ↑ | F1 @ 0,50 ↑ |
|---|---:|---:|---:|
| **Random Forest (seçilen)** | **0,7967** | **0,8255** | 0,5020 |
| XGBoost | 0,7955 | 0,8251 | 0,6016 |
| Logistic Regression | 0,7867 | 0,8067 | 0,5368 |
| Yapay sinir ağı (MLP 64+32) | 0,7804 | 0,8091 | 0,6349 |

**Seçilen modelin ayrı test dönemi sonucu (17.869 rezervasyon)**

| Ölçüt | Değer |
|---|---:|
| ROC-AUC | 0,778 |
| Average Precision | 0,728 |
| Doğruluk (accuracy) | 0,698 |
| Precision @ 0,50 | 0,870 |
| Recall @ 0,50 | **0,276** |
| Brier skoru | 0,182 |

**Önemli not:** %50 karar eşiğinde model iptal dediğinde büyük ölçüde haklıdır (precision %87), ancak gerçek iptallerin yalnızca yaklaşık %28'ini yakalar. Modelin sıralama başarısı iyi olsa da, hangi eşikte müdahale edileceği otelin maliyetlerine göre ayrıca belirlenmelidir. Model seçimindeki küçük AP farkları istatistiksel olarak anlamlı bir üstünlük göstermez.

Risk bantları: **%30'un altı Düşük**, **%30–%65 Orta**, **%65 ve üzeri Yüksek**. Bunlar gösterim amaçlı eşiklerdir; ekonomik olarak optimize edilmemiştir.

## API

Panel, aynı adresten bir REST API de sunar. Swagger belgesi: `http://127.0.0.1:8000/docs`

| Uç nokta | Açıklama |
|---|---|
| `GET /` | Web paneli |
| `GET /health` | Servis durumu, eşikler ve alan sınırları |
| `GET /api/metrics` | Deney raporu |
| `POST /predict` | Tek rezervasyon tahmini + SHAP açıklaması |
| `POST /predict/batch` | 1–500 rezervasyonluk toplu tahmin |

## Modeli yeniden eğitmek ve testler

```bash
cd hotelmind-ai
.venv/bin/python scripts/download_data.py      # veri setini indirir ve SHA-256 ile doğrular
.venv/bin/python scripts/train.py              # 4 modeli eğitir, en iyisini seçer
.venv/bin/python scripts/export_dashboard.py   # modeli web paneline aktarır
.venv/bin/python scripts/verify_browser.py     # tarayıcı–Python sonuç eşliğini doğrular
.venv/bin/python -m pytest -q                  # Python testleri
node tests/test_csv.mjs                        # JavaScript testleri (Node 18+)
```

## Proje yapısı

```
hotelmind-ai/
├── RUN_HOTELMIND.cmd        Windows için tek tıkla başlatma
├── src/hotelmind/
│   ├── config.py            Girdi alanları, eşikler ve sınırlar (tek kaynak)
│   ├── data.py              Veri temizleme ve tarihe göre bölme
│   ├── modeling.py          Dört algoritma ve ön işleme
│   ├── training.py          Model seçimi, son eğitim ve test
│   ├── explanation.py       SHAP açıklamaları
│   ├── export.py            Modelin tarayıcıya aktarımı
│   ├── api.py               FastAPI sunucusu
│   └── launcher.py          Boş port bulup paneli açan başlatıcı
├── dist/                    Web paneli (HTML, CSS, JavaScript)
├── models/                  Eğitilmiş model ve deney raporları
├── data/raw/                Kaynak veri seti
├── scripts/                 İndirme, eğitim, aktarma ve doğrulama betikleri
├── tests/                   Python ve JavaScript testleri
└── docs/                    Türkçe başlangıç rehberi, tez notları, değişiklikler
```

## Teknolojiler

Python 3.12 · scikit-learn · XGBoost · SHAP · pandas · FastAPI · Pydantic · Vanilla JavaScript (Web Worker ile tarayıcıda çıkarım)

## Sınırlamalar

- Veri, 2015–2017 yıllarına ait **iki Portekiz oteline** aittir; günümüz Antalya otellerindeki performansı doğrudan göstermez.
- Tarihe göre bölme geriye dönük bir karşılaştırmadır; iptal bilgisinin gerçekte ne zaman öğrenildiğini birebir canlandırmaz.
- Fiyat (ADR), depozito türü gibi alanların rezervasyon anındaki değerleri kaynakta garanti değildir.
- Misafir kimliği olmadığı için aynı misafirin tekrar eden rezervasyonları ayrılamaz.
- SHAP katkıları modelin öğrendiği **ilişkileri** gösterir, **nedensellik** göstermez.

## Belgeler

- [Türkçe başlangıç rehberi](hotelmind-ai/docs/START_HERE_TR.md)
- [Tez notları](hotelmind-ai/docs/THESIS_NOTES_TR.md)
- [Hata düzeltmeleri ve değişiklikler](hotelmind-ai/docs/DEGISIKLIKLER_TR.md)
- [Model kartı](hotelmind-ai/models/model_card.md)
- [Ayrıntılı İngilizce README](hotelmind-ai/README.md)

## Lisans ve kaynak

Kaynak kod [MIT lisansı](hotelmind-ai/LICENSE) ile sunulmuştur. Veri seti orijinal yazarlarına aittir ve kendi kullanım koşullarına tabidir:

> Antonio, N., de Almeida, A., & Nunes, L. (2019). *Hotel booking demand datasets*. Data in Brief, 22, 41–49. https://doi.org/10.1016/j.dib.2018.11.126

Üçüncü taraf bileşenler için: [THIRD_PARTY_NOTICES.md](hotelmind-ai/THIRD_PARTY_NOTICES.md)
