# 03: Canlı yayın olaylarını oyuna bağlama ve paketleme

**Ne işe yarar:** Yorum, beğeni, takip ve hediyeleri güvenli tek bir kapıdan oyuna bağlar; oyunu yayında
çalışacak tek bir klasör olarak paketler.
**Ne zaman:** Yayıncının oynadığı, izleyicilerin zorlaştırdığı ya da yardım ettiği bir oyun yaparken. Ana
mekanik oturmadan bu katmana başlama.
**Girdi:** platformdan bağımsız olay nesneleri, yayıncının hediye eşlemesi. **Çıktı:** olay kapısı, sahte olay
paneli, testler, paket.

## 0. Önce şu soruyu cevapla

> Hiç hediye gelmezse yayıncı ne oynuyor?

Cevap yoksa canlı katmanı kurma, önce kendi başına oynanan bir oyun yap. Temel düzen:

- Yayıncı oyunu gerçekten oynar.
- İzleyici zorlaştırabilir, yardım edebilir, isteğe bağlı olarak katılabilir.
- Hediye gelmediğinde oyun ve yayın durmaz.
- Tekrar tekrar hediye isteyen bir ekran tasarlama.

Kullanıcıya bir tablo göster, onaylamadan kodlama:

| İzleyici olayı | Oyundaki etki | Kalıcı sonucu |
|---|---|---|
| Küçük hediye | Küçük engel (örnek: küçük çamur topağı) | Dünyada iz kalır |
| Orta hediye | Büyük engel | Daha büyük iz |
| Büyük hediye | Toplu engel (örnek: çamur kovası) | Bir bölgeyi değiştirir |
| Yardım hediyesi | Yayıncıya yardım (örnek: su kovası) | İlerleme sağlar |
| Beğeni eşiği, yorum kelimesi, takip | İsteğe bağlı, kapatılabilir | Kısa tepki |

## 1. Bağlantıyı oyundan ayır

Oyun TikTok'a ya da başka bir platforma doğrudan bağlanmasın. Üç katman:

```text
Canlı yayın  ->  köprü / başlatıcı (yalnız okur)  ->  oyunun olay kapısı  ->  oyun eylemi
```

Köprü değişse de oyun kodu aynı kalır. Köprü hesap şifresi, çerez ya da oturum bilgisi istemez, yayına mesaj
yazmaz, yalnız herkese açık olayları okur, oyuna düz JSON gönderir, bağlantı koparsa oyunu durdurmaz,
platforma bağlanmadan çalışan bir deneme kipi sunar.

Kapalı kaynaklı bir başlatıcı ya da köprü kullanıyorsan onun portunu, anahtarını ya da iç protokolünü oyuna
gömme, kopyalama. Aşağıdaki genel kapıya uyan ince bir uyarlayıcı yaz.

## 2. Tek olay kapısı

Gerçek olaylar, sahte olaylar ve otomatik testler aynı işlevden geçsin:

```js
export function onLiveEvent(input) {
  const event = normalizeLiveEvent(input);   // doğrula, temizle, sınırla
  if (!event) return { ok: false, reason: "invalid" };
  showArrival(event);                         // kim, ne gönderdi: kısa bant
  routeEvent(event);                          // yorum ekrana, hediye eşlemeye
  return { ok: true };
}
```

Kabul edilen biçim:

```js
{
  type: "gift" | "like" | "comment" | "follow" | "share" | "join",
  user: { id: "stable-string", name: "visible-name" },
  gift: { id: "optional-platform-id", name: "optional-visible-name" },
  count: 1,
  text: "yalnız yorumlarda",
  fake: false
}
```

Temizlik kuralları: nesne olmayan girdiyi reddet; kimliği metne çevirip uzunluğunu sınırla; addan kontrol ve
yön değiştirme karakterlerini temizle, görünen adı en fazla 18 karakter yap; `count` pozitif tam sayı olsun,
`NaN`, negatif ve aşırı büyük değerleri reddet ya da sınırla; yorum dışında `text`'i yok say; dışarıdan gelen
nesneyi doğrudan oyun durumuna birleştirme.

## 3. Ham olay ile oyun eylemini ayır

Ham olay ekranda gösterilir; oyun mekaniği yalnız eşlemeden sonra çalışır. Bir hediye hem ham olay hem eylem
olarak iki kez mekaniğe girmesin.

```js
{ action: "small_obstacle", power: 1, user: { id: "42", name: "Ayşe" }, source: "gift", fake: false }
```

## 4. Eşlemeyi yayıncı seçsin

Eşleme koda gömülü olmasın, düzenlenebilir bir ayar dosyası ya da ekran olsun:

```json
{
  "small_obstacle": { "trigger": "gift", "giftId": null, "giftName": "Rose" },
  "large_obstacle": { "trigger": "gift", "giftId": null, "giftName": "GG" },
  "help":           { "trigger": "gift", "giftId": null, "giftName": "TikTok" },
  "likeAction":     { "trigger": "like", "threshold": 100, "action": null },
  "commentAction":  { "trigger": "comment", "keyword": null, "action": null }
}
```

Hediye adları yalnız örnektir; platform listesi ve adların dili değişebilir.

- Her eylem belirli bir hediyeye bağlanır. Jeton aralığına göre karar verme (bu projede reddedildi).
- Kimlik biliniyorsa kimlikle, bilinmiyorsa sadeleştirilmiş adla eşleştir. Hediye kimliğini yalnız gerçek
  bağlantıdan gelen ve mevcut ad eşlemesiyle uyuşan olaydan öğren. Sahte olay ve "Dene" düğmesi kalıcı
  eşlemeye yazamaz; testten önce ve sonra kayıtlı eşlemenin aynı olduğunu doğrula.
- Eşleşmeyen hediye rastgele bir eyleme dönüşmez; yalnız olay bandında görünür.
- Ayarları oyun açılmadan kaydet, oyun açıkken kilitle; kurallar yayının ortasında kaymasın.
- Her eylemin yanında bir "Dene" düğmesi olsun.

## 5. Her olay ekranda bir hikâye olsun

Her izleyici eylemi üç aşamadan geçer:

1. **Geliş:** gönderenin adı ve olay türü kısa bir bantta görünür.
2. **Etki:** nesne dünyaya gerçekten gelir (havadan uçarak, düşerek); sayı birden değişmez.
3. **Sonuç:** dünyada iz kalır (arabada yıkanabilir çamur gibi).

Yalnız "+10" yazıp değer değiştirme. Her efekti rastgeleleştir: başlangıç yönü, varış bölgesi, boyut, dönüş,
renk tonu, parçacık sayısı, ses perdesi. İki aynı hediye aynı görünmesin; bu projede tek tip çamur hemen fark
edildi ve reddedildi.

Varış bölgesini tam rastgele değil "torba" yöntemiyle seç: bölgeleri karıştır, torba bitmeden aynı bölgeyi
seçme, yeni torbanın ilk bölgesi bir önceki son bölgeyle aynı olmasın. Testler için rastgelelik tohum alsın.

## 6. Seri hediyeleri kaybetme

`count: 20` geldiyse 20 etkinin hepsi sıraya girmeli. Bu projede arasız 50 topakta, 40 öğelik eski bir iç
sıra yüzünden 10 topak kayboldu; oyunun önüne ayrı bir kuyruk konunca kayıp bitti.

```js
const MAX_QUEUE = 5000;          // olağan seri için koruma sınırı
const ACTION_INTERVAL_MS = 350;  // tekrarlar arası
```

- Her tekrar ayrı eylem; sırayla uygulanır; normal seride sessizce eylem düşürülmez.
- Hedef hazır değilse (araba henüz gelmedi) eylem sırada bekler.
- Kuyruk dolarsa sayıyı kaydet, yayıncıya uyarı göster. Kuyruğu tek karede boşaltma.
- Platformun seri hediyeyi nasıl bildirdiğine bak; seri sürerken gelen ara olayları ayrıca sayma.

Zorunlu testler: 20 ve 50 olay, 350 ms arayla ve arasız (hepsi kabul, hepsi sonuç); hedef yokken 20 olay
(hedef gelince 20 sonuç); eylem sürerken yeni seri (sıra bozulmamalı).

## 7. Sahte olay panelini önce yap

Gerçek yayına bağlanmadan şu düğmeleri kur: yorum, 20 beğeni, takip, her eşlenmiş hediye için ayrı düğme,
20'lik ve 50'lik seri, otomatik kalabalık, bağlantıyı kes, yeniden bağlan. Sahte olaylarda `fake: true`.

Gerçek yayında otomatik sahte yorumlar mutlaka kapanmalı; yoksa uydurma adlar gerçek yayında görünür.

## 8. Yorum ekranı güvenliği

Dışarıdan gelen metni yalnız `element.textContent = metin` ya da `ctx.fillText(metin, x, y)` ile yaz,
`innerHTML` asla kullanma. Bağlantıları `[link]`, telefon gibi uzun rakam dizilerini yıldızla değiştir,
yasaklı adları "misafir" yap, engellenen yorumu hiç gösterme. Ekranda son 6 yorum, oyun hazır olmadan gelen
en fazla 30 yorum beklesin, uzun yorum iki satırda kesilsin.

Filtre kusursuz değildir (araya işaret konmuş küfür, başka dil, siyasi slogan kaçabilir). Yayıncıya tek tuşla
yorum ekranını kapatıp temizleme imkânı ver; kapalıyken gelen yorumlar saklanmasın.

## 9. Dikey yayın ve uzun yayın

- Hedef 1080×1920, 9:16. Önemli kısım ortada kalsın; üstte platform düğmelerine, altta yaklaşık %20'lik
  alanda platform yorumlarına yer bırak. Kareyi gerçek telefon boyunda kontrol et.
- Olay bandı oyunun ana hareketini kapatmasın; hediye geldi diye yayıncının kontrolü elinden alınmasın.
- Menü açıldığında oyun durmasın; canlı olaylar gelmeye devam eder.
- Sohbet tuvalini yalnız içerik değişince çiz, çizim sayısına üst sınır koy (bu projede saniyede 32). Her
  karede yeniden çizilen en kötü durumda kare süresi 16,6 ms oldu; sınırla, saniyede bir yorum gelen dört
  saniyelik koşuda ortalama 8,85 ms ölçüldü.
- Parçacıklara ömür ve üst sınır koy, sesleri yeniden kullan, her olayda yeni büyük doku üretme.
- Yük testleri: 20.000 sahte olay, 60 dakikalık otomatik kalabalık, menü açıkken olaylar, bağlantı kopup
  gelmesi. Ortalama kare hızı, yavaş karelerin süresi, kuyruk uzunluğu ve bellek ölç.
- İzleyici adı ve yorum metnini günlüğe yazma; yalnız zaman, olay türü, sayı ve hata kodu.

**DUR VE GÖSTER (Kapı 6):** normal oyun, küçük engel, 20 olaylık kalabalık, yardım etkisi, yorum ekranı
açık/kapalı, 1080×1920 telefon görünümü.

## 10. İlk etkileşim donması

Açılışı ve ilk olayları ayrı ölç: soğuk açılış, hazır sinyali, ilk hediye, ilk parçacık, ilk ses, ikinci
hediye. İlk olayda donma varsa ağı, gölgelendirici derlemesini, yeni doku/geometri yüklemesini ve ses
başlatmayı ayrı ölç; sebebi ölçmeden varsayma. Bu projede ilk küçük çamur topağında GPU tarafında yaklaşık
1,7 saniyelik bekleme ölçüldü; sürücüde hangi işlemin buna yol açtığı doğrulanamadı. Açılışta görünmez bir
prova yapıp temizlemek (ön ısıtma: dört model ve efektlerin önceden hazırlanması) ilk topağı yaklaşık 0,1
saniyeye indirdi, ama toplam açılış yaklaşık 75 saniye sürdü. Kullanıcıya iki seçeneği sayılarla göster:

```text
Ön ısıtma yok: açılış X sn, ilk hediye donması Y ms
Ön ısıtma var: açılış A sn, ilk hediye donması B ms
```

Açılış uzunsa düz bekleme ekranı bırakma, ilerleme göster ("Hazırlanıyor · araba 3/4"). Köprü olay gönderse
bile oyun hazır sinyali verene kadar eylemleri beklet.

## 11. Paketleme

Tek klasör:

```text
dist/
  index.html
  src/
  assets/
  vendor/three/     three.js ve eklentileri yerel
  README.md
  LICENSE
  UCUNCU-TARAF-KAYNAKLAR.md
```

- Çalışma anında gereken her şey klasörde olsun; CDN'e güvenme. Paket aracı `node_modules`'u dışlıyorsa
  gerekli three.js dosyalarını açıkça ekle.
- Paket listesini yalnız açılışta yüklenen dosyalara bakarak çıkarma: bu projede teslim anında geç
  yüklenen bir kart ve video pakete girmemişti. Olayla yüklenen dosyaları açık bir ek listeye yaz.
- Ham modelleri, tasarım dosyalarını, test videolarını, `.env` dosyalarını, kişisel yolları, anahtarları
  pakete koyma. Paketteki dosyalarda kişisel yol ve yasaklı ad taraması yap.
- Yayımlanmış paketi yerinde değiştirme, sürüm numarasını artır.
- Başlangıç bütçesi önerisi (kullanıcıyla değiştir): paket 150 MB altı, soğuk açılış 30 saniye altı; aşılırsa
  gerçek ölçümü ve sebebini raporla. Bu projenin son paketi 151 dosya ve 121,87 MB idi.

Temiz bir klasörde prova: paketi kopyala, yerel sunucuyla aç, bütün modellerin yüklendiğini ve başarısız ağ
isteği olmadığını doğrula, her hediyeyi bir kez gönder, `count: 5` gönderip beş etkiyi say, seri testlerini
çalıştır, konsol hatalarını kaydet. Test ortamına gerçek ortamda olmayan şeyler (Node `Buffer`, `process`)
verme; bu projede gerçek ortamda olmayan bir nesne yüzünden ayarlar sessizce boş gitti ve testte görünmedi.

**DUR VE GÖSTER (Kapı 7):** prova sonucu, dosya listesi, boyut, açılış süresi, lisans listesi.

## 12. Yayına hazırlık ve gerçek yayın testi

Yayıncı akışı: oyunu seç, hediye eşlemesini düzenle, "Dene" düğmeleriyle her etkiyi gör, kaydet, dikey oyun
penceresini aç, yayın yazılımında (örnek: TikTok LIVE Studio) **pencere yakalama** kaynağı olarak bu pencereyi
seç, son kontrolü yap, yayını başlat, köprüye bağlan.

Tuzak: yayın yazılımında kaynak seçilirken oyun penceresi henüz yoksa yakalama kurulamaz ya da sonradan kopar.
Pencereyi önce bir bekleme ekranıyla aç, oyunu sonra aynı pencereye yükle.

**DUR VE GÖSTER:** sahte testler bitince yayıncıya yakalanacak pencerenin önizlemesini ve test sonuçlarını
göster. Gerçek yayını sen başlatma, yayıncı kendisi başlatır; o başlattığını söyleyince ölçüme geç.

Kısa gerçek yayın testinde: bağlantı süresini, olay türü başına sayıyı,
kopmaları kaydet; eşlenen hediyenin doğru eyleme, eşlenmeyenin hiçbir eyleme dönüşmediğini gözle doğrula;
sahte yorum görünmediğini kontrol et. Bu projenin ilk gerçek yayınında bağlantı 32 saniyede kuruldu, 128 olay
hatasız işlendi; bu tek yayınlık bir gözlemdir, garanti değildir.

## 13. Yayıncı güvenliği (README'ye de yaz)

> Bu, canlı yayının herkese açık olaylarını yalnız okuyan resmî olmayan bir bağlantıdır. Platform değişirse
> çalışmayı durdurabilir.

- Sorun "oyun açmak" değil, pasif ve yalnız hediyeyle hareket eden yayın biçimi olarak anlatılıyor. Yayıncı
  oyunu gerçekten oynasın, sohbetle ilgilensin, uzun süre sabit ekran bırakmasın, aynı hediye çağrısını
  tekrar tekrar yapmasın.
- Ban yememe ya da hediye özelliğinin kapanmaması garantisi verme. Yayından önce TikTok'un güncel kurallarına
  bakılmasını söyle. Doğrulanmamış ceza süreleri ya da "kamera şart" gibi kurallar yazma.
- İzleyiciden TikTok dışından para istenmesin. Şifre, çerez, tek kullanımlık kod, oturum verisi hiçbir yere
  verilmesin; köprü yalnız kullanıcı adıyla çalışabilmeli.
- Başkalarının kullanıcı adlarını ve yorumlarını kayıtta ya da videoda yayımlama.

## 14. Teslim listesi

- [ ] Oyun hediyesiz oynanıyor; tek olay kapısı var; ham olay ile eylem ayrı.
- [ ] Yayıncı eşlemeyi düzenleyebiliyor; eşleşmeyen hediye etki üretmiyor; ayarlar yayında kilitli.
- [ ] Sahte olay paneli var; gerçek yayında sahte yorumlar kapalı.
- [ ] 20 ve 50'lik seri kayıpsız; hedef yokken olaylar bekliyor.
- [ ] Her olayın geliş, etki ve kalıcı sonucu var; aynı hediye farklı görünüyor.
- [ ] Yorumlar HTML olarak yazılmıyor; sohbeti kapatma düğmesi var.
- [ ] 1080×1920 kareleri kullanıcı onayladı; 60 dakikalık yük testi geçti.
- [ ] Paket tek klasör, dosyalar yerel, temiz klasör provası geçti, boyut ve açılış ölçüldü.
- [ ] Günlüklerde izleyici adı ve yorum yok; README'de resmî olmayan bağlantı uyarısı var.
