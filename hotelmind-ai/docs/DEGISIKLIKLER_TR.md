# Hata düzeltmeleri ve değişiklik açıklaması

Bu belge, projede yapılan hata taramasında bulunan sorunları ve her birinin nasıl
düzeltildiğini açıklar. Modelin kendisi (ağaçlar, ağırlıklar, ölçülen metrikler)
**değişmedi**; README'deki tüm sonuçlar geçerliliğini korur.

## 1. Depo düzeni

**Sorun:** `.gitignore` yoktu. Python önbellek dosyaları (`__pycache__/*.pyc`) ve
kurulum çıktıları (`src/hotelmind_ai.egg-info/`) depoya girmişti; her kurulumda
değişip gereksiz farklar oluşturuyordu. README ayrıca "Git deposunda ham veri ve
model dosyası yok" diyordu, oysa ikisi de depodaydı.

**Düzeltme:** `.gitignore` eklendi, bu dosyalar takipten çıkarıldı. README'deki
cümle depodaki gerçek içerikle uyumlu hale getirildi.

## 2. API ile tarayıcı motoru aynı girdiyi farklı doğruluyordu

**Sorun:** Python API (Pydantic) gevşek modda çalıştığı için `"adults": true`,
`"lead_time": "130"` veya `lead_time: 1000000000000` gibi girdileri kabul
ediyordu. Tarayıcıdaki `engine.js` ise bunları reddediyordu. Aynı istek bir
ortamda çalışıp diğerinde hata veriyordu.

**Düzeltme:** `schemas.py` içindeki sayısal alanlar `strict=True` ile yalnızca
gerçek sayıları kabul ediyor. Her alana makul bir üst sınır eklendi
(`config.py` → `NUMERIC_LIMITS`). Sınırlar veri setindeki en büyük değerlerin
rahatça üzerindedir (örnek: veri setinde en uzun ön süre 737 gün, sınır 1000).
Aynı sınırlar tarayıcı motorunda ve form alanlarında da uygulanıyor.

Oda kategorisi **"P"** seçeneklerden çıkarıldı: ham verideki 12 "P" satırının
hepsinde misafir sayısı 0 olduğu için temizlemede eleniyordu, yani model bu
kategoriyi hiç görmemişti.

## 3. Eşik değerleri birden fazla yerde elle yazılıydı

**Sorun:** Risk eşikleri (%30 / %65) ve karar eşiği (%50) `config.py` dışında
`engine.js`, `app.js`, `index.html` ve `training.py` içinde ayrıca yazılmıştı.
Birini değiştirmek diğerlerini sessizce eski bırakırdı.

**Düzeltme:** Eşikler yalnızca `config.py` → `THRESHOLDS` içinde tanımlanıyor.
`model.json` ve `/health` yanıtı üzerinden panele aktarılıyor; paneldeki tüm
"%30 / %50 / %65" yazıları bu değerlerden dolduruluyor.

## 4. Sunucu açıkken model yenilenirse eski model kullanılıyordu

**Sorun:** API modeli dosya yoluna göre önbellekte tutuyordu, rapor dosyasını ise
her istekte yeniden okuyordu. Sunucu açıkken model yeniden eğitilirse panel yeni
raporu ama eski modeli gösteriyordu.

**Düzeltme:** Önbellek anahtarı artık dosyanın değiştirilme zamanını ve boyutunu
da içeriyor; dosya değişince yeni model otomatik yükleniyor.

## 5. Başlatıcıda port çakışması riski

**Sorun:** `launcher.py` boş portu bulup bırakıyor, sonra sunucuyu başlatıyordu.
Arada başka bir program portu alabilirdi. Windows'ta bu kontrol başka bir
programın kullandığı portu "boş" görebiliyordu.

**Düzeltme:** Port bir kez açılıp doğrudan sunucuya veriliyor. Windows'ta
`SO_EXCLUSIVEADDRUSE` ile özel bağlanma kullanılıyor.

## 6. Betikler yalnızca proje kökünden çalışıyordu

**Sorun:** `train.py`, `verify_browser.py` ve `generate_demo_data.py` varsayılan
yolları bulunulan klasöre göre arıyordu.

**Düzeltme:** Varsayılan yollar proje köküne göre çözülüyor.

## 7. CSV yüklemede gevşek sayı ayrıştırma

**Sorun:** `Number()` kullanıldığı için `0x10` (16) veya `1e3` (1000) gibi
değerler kabul ediliyordu.

**Düzeltme:** `csv.js` içine `parseCsvNumber` eklendi; yalnızca negatif olmayan
düz ondalık sayılar kabul ediliyor.

## 8. Küçük temizlikler

- `data.py` içindeki hiçbir şey yapmayan satır ve kullanılmayan `attrs` ataması
  kaldırıldı.
- Karışıklık matrisi elle yazılmış `0.5` yerine karar eşiği sabitini kullanıyor.

## 9. Bağımlılıklar ve uyarılar

- Starlette, test istemcisinde `httpx` kullanımını kullanımdan kaldırıyor;
  `httpx2` paketine geçildi (`requirements-tested.txt`, `pyproject.toml`).
- Küçük test verisinde MLP'nin beklenen `batch_size` uyarısı test ayarlarında
  susturuldu (davranış aynıdır; gerçek veride bu uyarı oluşmaz).

## Doğrulama

- Python testleri: **26/26** geçti (önceden 17); uyarı yok.
- JavaScript CSV testleri: **7/7** geçti; `npm run check` sorunsuz.
- Tarayıcı–Python uyumu (`scripts/verify_browser.py`): geçti. En büyük olasılık
  farkı 4.9e-7, SHAP farkı 5.6e-17.
- Panel, API ve tarayıcı modlarında gerçek tarayıcıda denendi; konsol hatası yok.

> Not: Yeni bağımlılık (`httpx2`) için mevcut sanal ortamda bir kez
> `pip install -r requirements-tested.txt` çalıştırılmalıdır.
