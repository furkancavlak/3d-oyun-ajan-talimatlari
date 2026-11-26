# 01: 3D modeli oyuna aktarma

**Ne işe yarar:** Yapay zekâyla üretilmiş ya da hazır alınmış bir GLB, FBX veya OBJ modelini doğru boyda, doğru
malzemeyle ve oyunun sistemleriyle (kir, yıkama, çarpışma, yürüme) çalışacak şekilde three.js oyununa koyar.
**Ne zaman:** Oyuna her yeni model eklenmeden önce.
**Girdi:** model dosyası, referans görseller, varsa oyundaki onaylı bir model. **Çıktı:** deneme GLB'si, ölçüm
raporu (JSON), karşılaştırma kareleri; kullanıcı onayından sonra oyuna kurulmuş model.

Örnekler araba üzerinden anlatılıyor; aynı adımlar başka sert nesnelerde (alet, kova, mobilya) de geçerli.

## 0. Başlamadan önce

- Kaynak modeli asla değiştirme. `assets/original/` altında sakla, kopya üzerinde çalış.
- OBJ ile birlikte başvurduğu `.mtl` ve doku dosyalarını, FBX ile birlikte harici dokuları aynı göreli klasör
  düzeniyle kopyala. Dönüştürdüğün GLB'yi boş bir klasörde yeniden aç; beklenen malzeme ve dokuları görmeden
  onay panosu hazırlama.
- Oyunda onaylı bir model varsa önce onun ölçülerini çıkar: metre boyu, ileri ve yukarı ekseni, zemin
  seviyesi, malzeme adları, UV düzeni, hangi kodun yüklediği. Yeni model bu sözleşmeye uyacak.
- Oyunda önceden onaylı model varsa yeni modeli bayrak arkasında yükle: `?model=deneme`. Bayrak yokken oyun
  birebir eski modeli açmalı. Bu ilk modelse bayrak ve eski model gerekmez; model doğrudan deneme olarak açılır.
- Deneme modeli yüklenemezse oyuncu için varsa onaylı modele dön, çökme. Test çıktısına istenen modeli,
  yüklenen modeli ve geri dönüş nedenini yaz. İkisi farklıysa denemenin kabul testini durdur ve onay karesi
  üretme. İlk modelde dönülecek model yoksa yükleme hatasını ekranda açıkça göster.
- Lisansı belirsiz modeli dağıtılacak pakete koyma.

## 1. Model üretiyorsan referans görselleri hazırla (örnek: Tripo)

Araba gibi nesnelerde en iyi sonuç **dört tutarlı görünümle** alındı: ön, sağ, arka, sol.

- Nesne her karede ortada ve **aynı büyüklükte** olsun. Bir denemede ön ve arka görünüm yan görünümden
  1,7 kat büyük verildi, araba tıknaz çıktı; görünümler eşitlenince sorun kalmadı.
- Teker tabanı, tavan ve tampon hizaları görünümler arasında tutsun. Işık ve perspektif benzer olsun.
- Sade arka plan kullan, çevrede başka nesne ya da gölge bırakma.
- Sağ ve sol görünümde kapı, ayna, jant gibi ayrıntılar birbirini tutsun.
- Gerçek bir aracı birebir yapacaksan eksik açıları uydurma. Farklı açılardan çekilmiş, çelişen sokak
  fotoğraflarından birebir sonuç alınamadı.
- Araba ve sert nesneler için T-poz gerekmez; T-poz yalnız iskeletlenecek insan benzeri karakterler içindir.
- Ağaç gibi hacimli nesnelerde de tek görsel kâğıt gibi ince sonuç verdi, dört görünüm hacimli verdi.

Bu projede Tripo'da çalışan ayarlar (karşılaştırmalı bir kalite testi değil, kullanılan yol):

- AI Model: P2.0, Akıllı Ağ (Smart Mesh), doku açık.
- Oyun için yaklaşık 25-50 bin üçgen sınıfı. Aynı arabanın HD sürümü 1.881.154 üçgen ve 67,7 MB çıktı,
  web oyunu için elendi; Akıllı Ağ sürümü 47.801 üçgende kaldı ve oyuna girdi.
- Dışa aktarım GLB, doku 4K.
- Dokuda gömülü parlama ya da gölge varsa ve araçta ışık kaldırma (Remove Lighting / de-light gibi) bir
  seçenek bulunuyorsa onu kullan, yoksa temel renk dokusunu temizle. Oyunun kendi ışığı dokudaki ışığın üstüne ikinci kez binmesin.

## 2. Oyuna almadan önce incele

`araclar/inspect_model.py` betiğini çalıştır:

```bash
blender -b --factory-startup --python-exit-code 1 --python araclar/inspect_model.py -- path/to/model.glb model-inspection.json
```

Komut bitince `model-inspection.json` dosyasının oluştuğunu ve geçerli JSON olduğunu doğrula. Her koşu için
yeni bir rapor adı seç; betik var olan dosyanın ya da modelin üstüne yazmaz, durur.

`--python-exit-code 1` şart: bu seçenek olmadan Blender, betik çökse bile "başarılı" (0) çıkış kodu
verebiliyor ve sen hatayı göremiyorsun.

Blender yoksa önce `gltf-transform --version` ile aracın kurulu olup olmadığına bak; kuruluysa
`gltf-transform inspect model.glb` kullan. Kurulu değilse ağdan paket indirileceğini kullanıcıya söyle, izin
almadan `npx` çalıştırma. FBX ve OBJ için dönüştürücü gerekir; yoksa kullanıcıya söyle. Araç yoksa sayı uydurma.
FBX ve OBJ bu projede uçtan uca denenmedi; içe aktarımda malzeme ve eksen kaybını ayrıca kontrol et, sonucu
kullanıcıya söyle.

Raporda olanlar: üçgen ve köşe sayısı, parça (mesh) sayısı, malzeme adları, doku boyutları, her parçadaki UV
katmanları, sınır kutusu, pivot noktaları, dosya boyu, basit geometri sağlığı. Ölçüler Blender birimindedir:
GLB'de bu metredir; FBX ve OBJ'de ölçeği bilinen bir ölçüyle karşılaştırmadan metre sayma (OBJ birim taşımaz).

Geometri sağlığına bak: sıfır alanlı yüz, açık kenar, non-manifold kenar. Güzel görünen bir render
geometrinin sağlam olduğunu kanıtlamaz; bir projede renderda görünmeyen binlerce çökmüş yüz çıktı.

Bu betik ters yüzleri ve UV atlas çakışmasını ölçmez. Modelin bir kopyasında Blender'ın Face Orientation
görünümüyle yüz yönlerini, UV düzenleyicide çakışma seçimiyle ikinci atlası ayrıca denetle. Yapamadıysan
sonucu "ölçülmedi" diye yaz; UV katmanının yalnız var olmasını başarı sayma.

## 3. İlk karar kapısı

Şunlardan biri varsa oyuna kurma, kullanıcıya göster ve sor:

- Yakın planda kullanılacak ana nesne yaklaşık 50 bin üçgeni ciddi biçimde aşıyor ya da milyonlarca üçgen.
- 8K doku var ama yakın planda faydası gösterilemiyor.
- Ayna, cam, teker, far gibi gereken parçalar eksik. (İlk Tripo arabasında sol ayna yoktu.)
- UV yok ya da oranlar açıkça bozuk.
- Lisans bilinmiyor.

Tek bir yakın plan modeli 180-200 bin üçgende de çalışabilir, ama bunu hedef sayma; önce 25-50 bin sınıfını
dene ve ölçerek karar ver.

**DUR VE GÖSTER (Kapı 1):** altı açıdan görünüş panosu, ölçüm özeti, kusur listesi, önerin.

## 4. Deneme GLB'sini hazırla

Tek ve yeniden çalıştırılabilir bir Blender betiği yaz. Elle düzeltip yalnız `.blend` dosyasında bırakma.

Kendiliğinden yapabileceklerin:

- bütün modele **eşit** ölçek (metreye getirme),
- oyunun ileri ve yukarı eksenine çevirme,
- zemine oturtma, pivotu zemindeki sınır kutusunun ortasına alma. Blender'da yukarı eksen Z'dir, zemini orada
  dünya Z ekseninde ölç. Sonra GLB'yi oyunun yükleyicisiyle aç ve oyunun kendi dönüşüm ve ofsetleri
  uygulandıktan sonra teker altının oyun dünyasında `y = 0` olduğunu doğrula. (Bir projede yükleyici modeli
  9,5 cm aşağı kaydırıyordu; dosyada teker altı bu yüzden 0,095'te tutuldu.)
- malzemeleri oyunun malzeme adlarına bağlama,
- gerekiyorsa ikinci UV atlası ekleme (bkz. 7. adım),
- doku boyutlandırma (yalnız 9. adımdaki aynı kare karşılaştırmasından ve kullanıcının seçiminden sonra),
- yeni bir dosya adına dışa aktarma (`assets/trial/model-adi.glb`).

Kullanıcı açıkça istemeden yapmayacakların: teker büyütme/küçültme, gövdeyi genişletme ya da basma,
süspansiyonu indirme, kaportayı yeniden biçimlendirme, eksik parçayı tahminle üretme, decimate/remesh ile
silueti değiştirme. Bir projede hatchback'e otomatik genişletme ve alçaltma yapıldı, sonuç "modeli bozmuşsun"
diye reddedildi. Başka bir arabada teker küçültme onaylandı, jipte ise büyük teker arabanın karakteriydi ve
küçültme geri alındı. Yani tek kural yok: her şekil değişikliği ayrı deneme, önce görsel.

Dışa aktardığın GLB'yi yeniden açıp ölç; Blender sahnesindeki ölçüye güvenme. Gerçek uzunluk biliniyorsa
onu kullan, bilinmiyorsa kullanıcıya sor. Onaylı modelle aynı görünsün diye orantısız büyütme yapma.

## 5. Malzemeleri bağla

Oyunun malzeme adlarını kullan. Örnek sınıflar: `paint`, `glass`, `tire`, `rim`, `chrome`, `front_light`,
`rear_light`, `black_trim`, `interior`. Oyun bu adlara davranış bağlayabilir (hangi yüzey kirlenir, teker
nerede, cam nasıl yansır).

Bir yüzü sınıflarken yalnız renge bakma; konumuna, yüz yönüne, bağlı olduğu parçaya ve referans görsele de
bak. Bir jipte cam yalnız doku rengiyle seçilince 50.095 yüzden yalnız 9'u cam sayıldı; eşik düzeltilince
1.919 oldu. Yanlışlıkla boya sayılan cam, parlak üçgen yamaları gibi göründü ve çamur tuttu.

PBR başlangıç değerleri:

- boya: `MeshStandardMaterial` (vernik gerekiyorsa `MeshPhysicalMaterial`),
- lastik: metalness 0, roughness yüksek,
- jant ve krom: metalness yüksek ama **saf beyaz renk ve sıfıra yakın roughness kullanma**. Patlamayı
  azaltan değerler bu projede renk çarpanı 0,62-0,72, roughness 0,34-0,42 oldu,
- farlar: beyaz patlamayı ayrıca kontrol et,
- iç mekân: ayrı koyu plastik.

Oyun kendi boyasını uyguluyorsa, dokulu modelin boyasını ezebilir. Dokulu modelde `paint` malzemesinin yeniden
boyanmasını kapat ya da modele özel ayar koy.

## 6. Camı ayrı denetle

Bir sınıf haritası karesi üret: cam yeşil, boya kırmızı, plastik mor, diğer gri. Kontrol et:

- cam açıklığı tamamen dolu mu, köşelerde delik var mı,
- kabin iç yüzleri dışarıdan görünüyor mu,
- cam yanlışlıkla boya sınıfında mı, kir ve yıkama sistemine doğru sınıfta mı giriyor.

Yansıma ayarı geometrideki deliği kapatmaz. Bir jip ön camında bükülmüş 24 üçgen ve köşe delikleri vardı;
malzeme ayarı işe yaramadı. Kullanıcı onayıyla eski cam söküldü, açıklığa 6 üçgenli düz bir cam kondu, cam
dışındaki hiçbir köşe yerinden oynamadı (ölçüldü: 0 m) ve sonuç onaylandı.

Gerçek saydam cam şart değil. Sıralama ve iç mekân sorun çıkarıyorsa koyu, opak cam daha sağlamdır.

## 7. Kir, yıkama ve UV

Oyunda nesnenin üstüne kir, boya ya da hasar "yazılıyorsa" model bunun için uygun UV'ye ihtiyaç duyar.

- Renk dokusu UV'si (`TEXCOORD_0`) olduğu gibi kalsın.
- Kir maskesi için ikinci, **çakışmasız tek bir atlas** ekle (`TEXCOORD_1`, three.js'te `uv1`).
- Yıkanabilir bütün parçalarda bu kanal olsun, hepsi aynı atlası paylaşsın.
- Önceden onaylı model varsa doku yoğunluğunu (texel/m²) onunkine eşitle. İlk modelse yoğunluğu ölç,
  `kararlar.md`'ye yaz; sonraki modeller buna eşitlenir.

Ders: ilk Tripo arabasında otomatik atlasın yoğunluğu 9.547 texel/m² idi ve aynı çamur tarifi arabada
referansın yalnız %41'i kadar çamur bıraktı. Yoğunluk referanstaki 16.205 texel/m²'ye eşitlenince davranış
yaklaştı; dokulu sürümde çamur miktarı referansın %97,6'sına çıktı. Bu sayı evrensel değil: kendi
projendeki değeri ölç.

Doğrula: kir gelişte görünüyor mu, su kiri azaltıyor mu, sayaç %100'e ulaşıyor mu, cam ve lastik istenmeyen
şekilde kirleniyor mu. Aynı kir tarifini uygulayıp kir miktarını ölç: önceden onaylı model varsa sonuçları
karşılaştır; ilk modelse tarifi ve ölçümü `kararlar.md`'ye yaz.

## 8. Çarpışma ve birinci şahıs

Oyuncu nesnenin etrafında yürüyor, üstüne çıkıyor ya da ona alet tutuyorsa yeni modeli de çarpışma
hazırlığından geçir (örneğin three-mesh-bvh). Kontrol et:

- oyuncu gövdenin içinden geçmiyor, teker ve aynada takılmıyor,
- kaputa ve tavana çıkılabiliyor, zıplama yetiyor,
- alet ışınları gerçek yüzeye çarpıyor ve kir maskesi çarpma noktasından okunuyor.

Model dönecek ya da hareket edecekse (trafikteki tekerler gibi) pivotu, dönme eksenini ve gerçek lastik
yarıçapını ayrıca ölç. Bir modelde ön tekerler dosyada 18° dönük kaydedilmişti, döndürülünce sallandı;
yarıçap jantdan hesaplandığı için teker %37 hızlı döndü.

## 9. Boyut, sıkıştırma, LOD

- Dokuları rolüne göre küçült. Düz renk ve maske haritalarında küçük adayları dene; boya, normal ve yazı
  haritalarında dikkatli ol. Bir projede yedi önemsiz harita küçültülünce araba 67,0 MB'tan 43,8 MB'a indi,
  boya haritaları küçültülünce metalik parıltı bozuldu ve geri alındı.
- 4K, 2K, 1K adaylarını aynı kamera karesinde karşılaştır, kullanıcı gözüyle seçsin.
- Draco, Meshopt ya da KTX2'yi ancak yükleyici ve çözücü dosyaları hazırsa kullan; ekledikten sonra
  açılışı yeniden ölç, çözücünün pakete girdiğini doğrula.
- Dosya boyutu tek başına açılışı belirlemiyor: 4,6 MB'lık model ile 70 MB'lık model aynı oyunda benzer
  hazırlık süresi verdi, çünkü ağır iş kir maskesi, çarpışma ve shader hazırlığıydı. İndirme ile hazırlamayı
  ayrı ölç.
- Tek ve yakında görülen ana nesnede önce LOD'suz ölç. Çok sayıda ya da uzakta çizilecek nesnelerde (ağaç,
  trafik) yakın/orta/uzak LOD üret; aynı pivot, ölçek ve malzeme adlarını koru, geçişte zıplama olmasın.

## 10. Oyuna deneme olarak bağla ve kanıt hazırla

- Yükleyici en az bir mesh, `position`, gerekiyorsa `uv1`, adlı malzemeler ve sonlu sınır kutusu arasın.
  Önceden onaylı model varsa: bayrakla yükle, denetimden geçmezse onaylı modele dönsün. İlk modelse: bozuk
  bir dosyayla dene; ekranda görünür hata çıksın, oyun çökmesin.
- Ölç: üçgen, parça, draw call, dosya boyu, soğuk ve sıcak açılış, model hazırlama süresi, sabit kamerada
  120 kare süresinin ortancası, kir miktarı. Önceden onaylı model varsa ikisini dönüşümlü ölç (eski, yeni,
  eski, yeni) ve aynı tarifle kıyasla. İlk modelse bu sayılar sonraki modeller için başlangıç kaydıdır;
  `kararlar.md`'ye yaz. Başsız tarayıcı sayıları gerçek bilgisayarla aynı değildir; son ölçümü hedef cihazda yap.
- Aynı kamera, ışık ve çözünürlükte kareler: ön çapraz, arka çapraz, yan, ön, arka, teker yakın, cam
  yakın, temiz, kirli, su vururken, yarı yıkanmış, tam temiz, malzeme sınıf haritası, tel kafes; önceden
  onaylı model varsa eski | yeni yan yana. Ayrıca 6-8 saniyelik video: yaklaş, su tut, yanına yürü,
  mümkünse üstüne çık.

**DUR VE GÖSTER (Kapı 2; oyuna sonradan eklenen modelde Kapı 4):** kare panosu (varsa eski | yeni), sınıf
haritası, ölçüm tablosu, bilinen kusurlar, yaptığın şekil değişikliklerinin tam listesi (olmamalı ya da onaylı
olmalı), geri dönüş yolu (ilk modelde: kaynak dosya ve yedek). Sor:

> "Modelin şekli, tekerleri, camları, boyu ve oyundaki ışığı kabul mü? Oyuna kalıcı olarak kurayım mı?"

Onay gelmeden kalıcı kurulum, paketleme ya da yayın yapma.

## 11. Belirti, neden, düzeltme

| Belirti | Olası neden | Düzeltme |
|---|---|---|
| Kir çok az tutuyor | İkinci UV atlası seyrek | Atlas yoğunluğunu ölç. Onaylı model varsa ona eşitle; ilk modelse aynı kir tarifiyle birkaç yoğunluk dene, aynı açıdan göster, kullanıcının seçtiğini kaydet |
| Su vuruyor ama sayaç saçma | UV yok, çakışıyor ya da parçalarda farklı atlas | Bütün parçalarda `TEXCOORD_1`, tek çakışmasız atlas |
| Far ve krom bembeyaz patlıyor | Saf beyaz renk, çok düşük roughness | Renk çarpanını düşür, roughness'ı artır, aynı ışıkta yeniden çek |
| Cam üçgen üçgen parlıyor | Cam boya sınıfında ya da normaller bölünmüş | Sınıf haritasıyla ayır, roughness'ı artır, gerekirse düz cam |
| Cam köşesi hep koyu | Malzeme değil, delik ve arkadaki iç yüz | Eski camı sök, açıklığa tek düz cam koy, dış geometri hareketini ölç |
| Model havada ya da zemine gömülü | Ölçek, eksen, pivot ya da oyunun kendi ofseti | Dışa aktarımdan sonra sınır kutusunu ölç, teker altını zemine getir |
| Model tıknaz | Görünümler farklı ölçekte ya da orantısız ölçek | Görünümleri eşitle, gerçek ölçüyü kullan |
| Dönen teker sallanıyor | Teker dosyada dönük ya da pivot yanlış | Ekseni, merkezi ve lastik yarıçapını ölç |
| Dokulu modelin rengi kayboluyor | Oyun `paint` malzemesini yeniden boyuyor | Bu modelde boyamayı kapat ya da ayrı ayar |
| Model görünüyor ama yürünemiyor | Çarpışma eski modele bağlı | Yeni modeli çarpışma hazırlığına bağla, kapsül ve zemin ışınını dene |
| Küçük dosya ama geç açılıyor | Maske, çarpışma ya da shader hazırlığı | İndirme ve hazırlamayı ayrı ölç, shader'ı önceden derle |
| "Düzeltmeden" sonra model bozuk | Otomatik teker/gövde değişikliği | Kaynak şekle dön, yalnız ölçek, zemin, malzeme, UV uygula |
| Doku oyun ışığıyla çelişiyor | Gölge ve parlama dokuya gömülü | Işık kaldırma seçeneği ya da dokuyu temizle |

## 12. Kabul listesi

- [ ] Kaynak model değişmedi, lisans kayda geçti.
- [ ] Ölçü metre olarak doğru, eksenler doğru, nesne zeminde (tekerliyse tekerler), pivot doğru.
- [ ] Üçgen, parça, malzeme ve doku raporu var.
- [ ] Oyun kir/yıkama kullanıyorsa: gereken bütün parçalarda ikinci UV var, atlas çakışmasız.
- [ ] Malzeme sınıf haritası incelendi; modelde varsa cam, far, krom ve teker yakın planı geçti.
- [ ] Oyun kullanıyorsa: kir, su, ıslaklık ve sayaç çalışıyor.
- [ ] Oyuncu nesneye çarpıyor ya da üstüne çıkıyorsa: çarpışma, yürüme ve zıplama çalışıyor.
- [ ] Soğuk ve sıcak açılış ölçüldü. Önceden onaylı model varsa kare süresi onunla kıyaslandı.
- [ ] Önceden onaylı model varsa: bayraksız oyun değişmedi, bozuk dosyada onaylı modele dönüyor.
      İlk modelse: bozuk bir dosyayla denendi, ekranda görünür hata mesajı çıkıyor ve oyun çökmüyor.
- [ ] Kullanıcı kare panosunu onayladı.

Bir kutu bu model ya da oyun için geçerli değilse işaretleme; yanına "geçerli değil" ve nedenini yaz.
