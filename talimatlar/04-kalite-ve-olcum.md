# 04: Kalite kapıları ve ölçüm

**Ne işe yarar:** "Bitti" demeden önce neyin, nasıl kanıtlanacağını söyler; yazman gereken küçük ölçüm
araçlarını tarif eder.
**Ne zaman:** Her aşamada, her DUR VE GÖSTER kapısından önce.
**Girdi:** çalışan oyun ya da deneme sürümü. **Çıktı:** kareler, kısa videolar, ölçüm JSON'ları, kullanıcı hükmü.

## 1. Üç ayrı kapı

Her mekanik ve her görsel değişiklik üç kapıdan geçer, biri diğerinin yerine geçmez:

1. **Kod:** otomatik test geçer (Node testleri, başsız tarayıcıda konsol hatası yok).
2. **Ölçüm:** sayı alınır (süre, yüzde, kare süresi, dosya boyu, bellek).
3. **Göz ve his:** kullanıcı karelere bakar ya da kendisi oynar, hüküm verir.

Örnek: sayaç "%100 temiz" gösterirken kanıt karesinde ön camda üç turuncu leke ve kaporta kenarında çamur
vardı. Kod kapısı geçti, göz kapısı geçmedi.

## 2. Kanıt nasıl hazırlanır

- Önce/sonra karelerini **aynı kamera, aynı ışık, aynı çözünürlük ve aynı rastgelelik tohumuyla** çek.
- Panoyu `önce | şimdi | hedef` düzeninde hazırla.
- Göstermeden önce her kareyi kendin tam boy aç ve bak. Küçük önizlemede kusur görünmez.
- Kareyi telefon boyuna (360×640) küçültüp yazıların ve ana etkileşimin okunduğunu kontrol et.
- Hareket gerektiren şeylerde (su, çamur akışı, yürüme) kare yetmez, 6-20 saniyelik video çek.
- Bilinen kusurları kanıtın yanına yaz.
- Kanıttan sonra kod değişirse kanıt geçersizdir, yeniden üret.

## 3. Yazman gereken ölçüm araçları

Projeye göre uyarla; hepsi başsız tarayıcı (Playwright) ya da Blender ile çalışır. Sonuçlar JSON'a yazılsın.

| Araç | Ölçtüğü |
|---|---|
| `tools/inspect_model.py` | Modelin üçgen, parça, malzeme, doku, UV, boy bilgisi (bu depoda hazır: `araclar/inspect_model.py`) |
| `tools/startup_measure.py` | Sayfanın hazır olma süresi, uzun ana iş parçaları, ilk karelerin süresi; soğuk ve sıcak açılış |
| `tools/proof_capture.py` | Verilen kamera listesinden aynı tohumla kareler; önce/sonra panosu |
| `tools/viewer_capture.py` | 9:16 yayın kadrajında kısa video ve telefon boyunda kareler |
| `tools/tool_measure.py` | Her alet seviyesiyle nesneyi baştan sona temizleme süresi |
| `tools/first_use_trace.py` | İlk olay, ilk efekt, ilk yeni model anındaki donmalar |
| `tools/load_measure.py` | İstek sayısı, toplam MB, başarısız istekler |
| `tools/performance_measure.py` | Ortalama ve yavaş kare süreleri, tahmini GPU belleği |

Oyun bunları kolaylaştırmak için test kancaları sunsun (`window.__ready`, `window.__renderDt`,
`window.__debugState()` gibi; bkz. `02`).

## 4. Ölçüm kuralları

- Soğuk tarayıcıyla aç, sonra sıcak önbellekle yeniden aç; ikisini ayrı yaz.
- İlk kullanım ile ikinci kullanımı ayrı ölç.
- Süreye bağlı her şeyi (köpüğün azalması, parçacık ömrü) 60 ve 144 FPS taklidiyle dene.
- Başsız tarayıcı sayıları gerçek bilgisayarla aynı değildir; son ölçümü hedef cihazda yap ya da
  kullanıcıdan iste.
- Kısa bir parçayı ölçüp bütüne oranlama; tam turu gerçekten oyna ya da oynat.
- Ölçemediğin şeyi "ölçülmedi" diye yaz, tahmini sayıyı ölçüm gibi sunma.

## 5. Donma ve yavaş açılış teşhisi

Önce ağ isteklerine bak. Ağ suçlu değilse sırayla ayrı ayrı ölç: gölgelendirici derlemesi, render hedefi
kurulumu, geometri ve doku yüklemesi, `readPixels`, çarpışma (BVH) hazırlığı, CPU tarafı hazırlık.

Bir projede açılış donmasının sebebi dosya boyutu sanılıyordu; ölçünce gölgelendirici derlemesi çıktı.
Büyük gölgelendirici parçalanıp `compileAsync` ile arka planda derletilince açılış 32,7 saniyeden 11,9
saniyeye, tarayıcının kilitlendiği süre 32,1 saniyeden 4,9 saniyeye indi. Gölgelendiriciye büyük bir ek
yaptıktan sonra açılışı her seferinde yeniden ölç.

## 6. Sık görülen sorunlar

| Sorun | Önce bak | Düzeltme |
|---|---|---|
| Model görünmüyor, dev ya da minik | Sınır kutusu, birim, kameranın near/far değerleri | Ölçeği kopyada düzelt, sabit açıdan yeniden çek |
| Model 90° dönük | İleri/yukarı eksen, uygulanmamış dönüşüm | Dönüşümü betikle uygula, yeniden dışa aktar |
| Malzeme patlıyor ya da kararıyor | Renk uzayı, metalness, roughness, alpha | Malzemeleri adla eşleştir, aynı ışıkta karşılaştır |
| Yakından model bozuk | Geometri sayımı (sıfır yüz, açık kenar) | Geometriyi düzelt; yalnız renderdan karar verme |
| Açılış donuyor | Uzun işler, shader derlemesi, ilk kare süreleri | Ağır işi böl, önceden ya da async derle, yeniden ölç |
| Test geçiyor ama görüntü yanlış | Tam boy kanıt karesi | Göz kapısını kod kapısından ayır |
| Arayüz web sayfası gibi | Gerçek oyun karesi üstünde tasarım | Oyuna ait şekil, derinlik, simge |
| Kamera rahatsız ediyor | Sallantı, görüş açısı değişimi, bulanıklık | İstenmeyen efekti kaldır |
| Lisans bilinmiyor | Kaynak sayfası, lisans dosyası | Dağıtıma koyma, alternatif iste |
| Blender betiği "başarılı" ama çıktı yok | Çıkış kodu | `--python-exit-code 1` ile yeniden çalıştır, stderr'i oku |
| Araç eksik | Sürüm ve komut kontrolü | Kullanıcıya söyle, izin al, kurmadan önce ne yapacağını anlat |
