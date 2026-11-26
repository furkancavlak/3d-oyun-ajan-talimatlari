# 02: Bu tarz bir 3D oyun nasıl yapılır

**Ne işe yarar:** three.js ile, tek güçlü etkileşime dayanan (örnek: arabayı yıkamak), görüntüsü yüksek çıtalı,
birinci şahıs bir tarayıcı oyununu boş klasörden paketlenebilir hâle getirir.
**Ne zaman:** Yeni oyuna başlarken ya da dağınık bir denemeyi oynanabilir oyuna çevirirken.
**Girdi:** referans video, ana etkileşim, model(ler), hedef cihaz. **Çıktı:** ölçülmüş, test edilmiş,
kullanıcının adım adım onayladığı bir oyun.

## 0. Kalite çıtasını kullanıcıyla sabitle

Kullanıcıdan bir referans video ya da oyun klibi iste. Referansı kopyalama, ayrıştır:

- ışık ve günün saati, kameranın nesneye uzaklığı, mekânın doluluğu,
- bloom ve renk düzeni, etkileşimin kaç görünür aşaması olduğu,
- suyun ya da parçacığın gerçekte ne kadar karmaşık olduğu.

Ders: "kaliteli his" çoğu zaman pahalı fizikten gelmez. Araba yıkama referansında su basitti; etkiyi yakın
kamera, güçlü alçak güneş ışığı, gerçek bir mekân ve birkaç yıkama aşaması (su, köpük, sünger) yapıyordu.
Boş bir sahnede düz öğle ışığı ve uzak sabit kamerayla yapılan ilk deneme "çok basit" bulundu.

Model önce `01` dosyasının 2. ve 3. adımlarından (Kapı 1) geçsin. Sonra bir görünüş karesi hazırla (ışık,
kamera, model). **DUR VE GÖSTER (Kapı 2).** Onay gelmeden bütün oyunu kurma.

## 1. Önce tek dikey kesit

İlk hedef yalnız şu: bir model, bir alet, bir etkileşim, bir kamera, küçük bir mekân, başlangıç ve bitiş.
Araba yıkama için: araba yüklenir, tek su aleti çalışır, çamur görünür şekilde azalır, oyuncu arabanın
etrafında dolaşır, temizliğin bittiği anlaşılır.

İkinci model, ekonomi, trafik, menüler, canlı yayın bağlantısı bu aşamada yok. Oyun dikey yayında
oynanacaksa ilk günden 9:16 kadrajda kontrol et.

## 2. Her değişikliği deney olarak yönet

Her turda **tek** bileşeni değiştir:

1. Çalışan sürümü yedekle.
2. Yeni davranışı bayrakla aç (`?deneme=su2`) ve eski/yeni arasında geçiş tuşu koy.
3. Aynı kamera ve aynı girdilerle önce/sonra karesi ya da kısa video üret.
4. Kullanıcıdan hüküm iste: `KALDI`, `GERİ`, `AYAR`.
5. Hükmü `kararlar.md`'ye yaz. Hüküm gelmeden başka görsel değişikliği bunun üstüne ekleme.

Kullanıcının sözü belirsizse kurmadan önce seçenekli kısa bir soru sor. Bir projede "parça parça çamur"
yanlış anlaşıldı ve bütün bir tur boşa gitti.

## 3. Bileşenleri sırayla çöz

İşe yarayan sıra: model ve görünüş, değişen yüzey (çamur), su, köpük/sünger, birinci şahıs hareket, alet
seviyeleri, temizlik sayacı, mekân, oyun döngüsü, arayüz, ses, canlı olaylar. Her biri ayrı onay.

### Model ve görünüş

Ölçek, yön, UV, malzeme ve en yakın oynanış mesafesindeki kaliteyi doğrula (bkz. `01`). Işığı, gölgeyi ve
rengi ilk aşamada kur. Mekân geçici olabilir; ışık ve kamera geçici olmamalı. Bir varlığı model, doku, oyun
zincirinin tamamından geçirmeden seri varlık üretme.

### Çamur ya da değişen yüzey

Çamuru temiz/kirli diye iki değerle tutma. UV alanında bir **kalınlık maskesi** kullan. Örnek kanallar:
R çamur kalınlığı, G yeni darbe, B ıslaklık.

Her su geçişi bir katmanı inceltsin: kalın mat çamur, ıslak koyu çamur, lekeli boya, temiz boya (bir noktada
3-4 geçiş). Aynı yerde beklemek az, süpürmek çok temizlesin.

Reddedilenler: tek geçişte silinme ("tekte temizleniyor"), her yerde aynı hızda solma ("sadece zaman farkı
var gibi"), arabaya sarılmış çamurlu zemin fotoğrafı ("piksel piksel dümdüz kâğıt gibi"), aynı çamur
lekesinin tekrar tekrar kullanılması. İşe yarayan: rastgele biçimli, renkli, boylu ve açılı topaklar;
havadan uçarak gelme; arabaya çarpma; yüzeyde yer çekimiyle kayıp kenardan damlama.

### Su

Havadaki jet ve sis ile yüzeyde kalan su ayrı şeylerdir.

- Sıçrama küçük olsun, oyuncunun görüşünü kapatmasın: oyuncu temizlediği yeri görmeli.
- Gövdeden akan suyu büyük küre parçacıklarla çizme, boncuk gibi toplanmış görünür. Yüzeyin kendi
  malzemesinde ince ıslak hat olarak çiz.
- Suyun vurduğu yerde koyu, kenarı kabarık bir "ıslak plaka" çizme, boyaya gömülmüş gibi durur. Islak boya
  yalnız biraz daha parlak olsun.
- Kullanıcı stilize çizgi istemedikçe suyu beyaz çizgilerle temsil etme; bu projede reddedildi.

### Köpük ve sünger

İlk aday: saf beyaz olmayan, yarı saydam, sütlü bir tabaka. Düz beyaz tabaka ("suyun üstüne beyaz bir şey
gibi") ve iri tek tek kabarcıklar reddedildi. Bu bir zevk kararıdır, son şekli kullanıcı seçer.

Teknik tuzak: köpüğün azalmasını her karede çok küçük bir sayı çıkararak yapma. Düşük hassasiyetli dokuda
yuvarlanır ve yüksek kare hızında köpük saniyeler içinde biter. Süreye bağlı ya da seyrek adımlı azalt;
60 ve 144 FPS'te aynı sonucu ver.

Sünger gibi elle sürülen aletlerde kullanıcı fareyle zorlanıyorsa çözümü önce araştır, seçenek sun, onaysız
kurma. Bu projede "eli fareden ayrı gezdirme" denemesi daha kötü bulundu ve geri alındı.

### Birinci şahıs

Varsayılan: WASD, fareyle bakış, sabit görüş açısı, sabit kamera yüksekliği; kamera sallantısı, yana yatma,
koşarken görüş açısı değişimi ve elde aletin sallanması yok. Bu projede hepsi denendi ve reddedildi
("dümdüz yürüsün"). Nesnenin üstüne çıkabilmek ise beğenildi. Dikey 9:16'da daha geniş görüş açısı gerekti
(dikey 90°).

Aleti her karede nişan noktasına döndürmek yakın yüzeylerde sert savrulma yapar; kamera uzayında sabit yön
kullan. Aleti yalnız duran karede değil, fare hızla dönerken ve nesneye yaklaşırken de dene.

### Alet seviyeleri ve denge

Her seviye için ayrı değerler tut (güç, genişlik) ve hepsini tek ayar dosyasına koy. Tur süresi hedefini
kullanıcıyla belirle. Bu projede tasarım hedefi en güçlü aletle 4-6 dakika, en zayıfla 15-20 dakikaydı; bu
evrensel değil.

Kısa bir lekeyi temizleyip bütün nesneye oranlama yapma: bu projede böyle "ölçülen" süreler, gerçek tam
yıkamada çok farklı çıktı. Her aletle nesneyi baştan sona gerçekten temizle ve süreyi tut. Oranları (su
gücü, kova etkisi, kir miktarı) en sonda, bütün sistemler bitince ayarla.

### Temizlik sayacı

Sayaç kullanıcının gözündeki "temiz" ile aynı şeyi ölçmeli. Yüzeyleri ayır: sayılan ve rahat ulaşılan,
görünen ama küçük süs parçaları (çevresi temizlenince onlar da temizlensin), görünmeyen ya da ulaşılamayan.

Bu projede otomatik test %100'e ulaşırken insan son kiri bulamadı; dar köşelerde zorunlu kir kaldırıldı ve
kalan kiri kısa süre gösteren bir yardım eklendi. Kabul kapısı: kullanıcı nesneyi kendi eliyle %100'e
getirebiliyor.

### Mekân, arayüz, ses

- Mekânı ana etkileşim onaylandıktan sonra büyüt. Önce konsept karesi, kullanıcı yönü seçsin; yakın alan
  gerçek 3D, uzak alan gerekirse katmanlı 2D. Varsayılan sürüme ancak onaydan sonra geçir.
- Arayüzü web paneli gibi yapma: gerçek oyun karesi üstünde konsept, kullanıcı seçsin, süsleri çizilmiş 2D
  parça olarak çıkar, canlı değerleri kodla yerleştir. 1080×1920 ve 360×640'ta kontrol et. Önemli sonuç
  ekranı kendi kendine kaybolmasın, oyuncunun tuşunu beklesin.
- Sesleri gruplara ayır (ana, su, efekt, arayüz). Sesi ilk tıklamada başlat. Eksik ses dosyası oyunu
  durdurmasın. Kullanıcı kulakla dinleyip onaylamadan "ses tamam" deme.

## 4. Mimari

Her sistem ayrı modül, tek sahibi olsun:

```text
src/
  main.js          giriş, sahne, döngü
  player.js        birinci şahıs hareket ve çarpışma
  vehicle.js       modelin yüklenmesi, malzemeler
  water.js         su jeti ve parçacıklar
  mud.js           çamur topakları ve akışı
  washing.js       kir maskesi (kalınlık, ıslaklık)
  foam.js          köpük ve sünger
  environment.js   mekân
  audio.js         ses grupları
  counter.js       temizlik sayacı
  game.js          oyun kuralları (saf JavaScript, ekrandan bağımsız)
  game-config.js   bütün sayılar tek yerde
  live-events.js   canlı olay kapısı (bkz. 03)
test/              Node testleri
tools/             ölçüm betikleri (bkz. 04)
assets/
```

- Oyun döngüsünü ve ekonomiyi saf JavaScript modülünde tut, Node testleriyle tarayıcısız dene. Bu projede
  döngü önce kâğıt üstünde ve bir simülasyonla çözüldü, görsel kısım ondan sonra geldi.
- Görsel katman kurallara olay göndererek bağlansın. Canlı yayın platformunun ayrıntısı oyun koduna
  yayılmasın.
- Ajanların başsız test edebilmesi için URL bayrakları (`?deneme=...`, `?kayit=1`) ve test kancaları ekle
  (`window.__ready`, `window.__addMud(type)`, `window.__cleanliness()`, `window.__resetCar()`). Bunlar
  oyuncuya görünmesin.
- Kanıt üretildikten sonra kod değişirse eski kanıt geçersizdir; yeniden üret.

## 5. Yol haritası

Her aşama bir kapıyla biter. Kapı geçilmeden sonrakine geçme.

| Aşama | İçerik | Kapı |
|---|---|---|
| A. İskelet | three.js, yerel sunucu, model yükleme, kamera, ışık, bayraklar, başsız kare alma, ilk açılış ölçümü | Kullanıcı görünüş karesini onaylar |
| B. Ana mekanik | ana alet, kir maskesi, kademeli temizlenme, birinci şahıs, tek araçla baştan sona kullanım | Kullanıcı oynar, onaylar |
| C. Güvenilir bitiş | sayaç, yüzey sınıfları, kalan kir yardımı, gerçek tam tur süresi | Kullanıcı %100'e kendisi ulaşır |
| D. Oyun döngüsü | saf `game.js`, tek ayar dosyası, başla/oyna/bitir/ödül/yeni tur, Node testleri | Görselsiz testler geçer |
| E. Oynanabilir kesit | başlatma, iki tam tur, geçici arayüz, olaysız oynanış | Döngü oyun gibi hissettirir |
| F. İçerik ve mekân | onaylı mekân, yeni modeller (her biri `01` ile), alet modelleri, ortam olayları | Her varlık ayrı onay |
| G. Arayüz ve ses | konsept seçimi, özel panel, sonuç ekranı, ses ayarları, telefon boyu kontrol | Kullanıcı onayı |
| H. Canlı olaylar | `03` dosyası | Sahte olay testleri geçer |
| I. Optimizasyon | soğuk/sıcak açılış, ilk kullanım donmaları, doku boyları, GPU belleği, zayıf cihaz | Ölçüm raporu |
| J. Paket | testler, olayla geç yüklenen dosyalar listede, temiz klasör provası, lisanslar | Kullanıcı baştan sona gerçek bir tur oynar |

Son kapı: kullanıcı paketi baştan sona oynamadan "bitti" deme.
