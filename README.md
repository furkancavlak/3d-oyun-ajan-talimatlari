# 3D Oyun Ajan Talimatları

> **Kullanım şartı:** Kullanmak, alıp geliştirmek ve üstüne kendi işini yapmak serbest. Alıp "ben yaptım"
> diye sahiplenmek, kendi sisteminmiş gibi tanıtmak yasak. Video çekerken ya da paylaşırken kaynağı göster:
> 3D Oyun Ajan Talimatları, Furkan Cavlak, github.com/furkancavlak/3d-oyun-ajan-talimatlari (ayrıntı `LICENSE` dosyasında).

Bu depo hazır bir oyun değil. Yapay zekâ ajanına (Claude Code, Codex, Cursor ve benzerleri) verdiğin
**talimatlar**. Ajan bunları okuyup iki işi senin yerine yöntemli şekilde yapar:

1. **Kendi 3D modelini oyuna aktarmak.** Tripo gibi bir araçla ürettiğin ya da hazır aldığın GLB, FBX veya OBJ
   modelini ölçüp düzeltir, oyuna doğru boyda ve doğru malzemeyle koyar.
2. **Bu tarz bir 3D oyunu kurmak.** Tarayıcıda çalışan, birinci şahıs, tek güçlü etkileşimi olan bir oyunu
   (örnek: araba yıkama) adım adım, her adımda sana göstererek kurar. İstersen canlı yayın olaylarına
   (hediye, beğeni, yorum) bağlanacak şekilde hazırlar.

İçindeki kurallar, TikTok araba yıkama oyununu yaparken yaşananlardan çıkarıldı: neyi denedik, neyi
beğenmeyip geri aldık, neyi ölçünce gerçek sebebi bulduk.

## Nasıl kullanılır

1. Bilgisayarında yapay zekâ ajanını aç (Claude Code, Codex, Cursor...). Boş bir proje klasöründe başla.
2. Ajana şunu yaz:

   ```
   Şu depodaki talimatları oku ve uygula, bana bu yöntemle 3D oyun kur:
   https://github.com/furkancavlak/3d-oyun-ajan-talimatlari
   ```

3. Ajan sana birkaç soru sorar: hangi model, hangi oyun, ana etkileşim ne, referans görüntü var mı.
   Cevapla.
4. Ajan önce küçük ama baştan sona çalışan bir parça yapar ve sana gösterir. Beğenirsen "kaldı",
   beğenmezsen "geri" ya da neyin değişmesi gerektiğini söyle. Her adım böyle ilerler.

Ajan bağlantıyı açamazsa depoyu indir (Code > Download ZIP) ve klasörü projenin içine koy, ajana
"talimatlar bu klasörde" de.

## İçindekiler

| Dosya | Ne işe yarar |
|---|---|
| `AGENTS.md` | Ajanın ilk okuduğu dosya: okuma sırası, ilk sorular, altın kurallar, durup sana göstereceği yerler |
| `talimatlar/01-modeli-oyuna-aktarma.md` | Modeli incele, ölçekle, malzemeleri bağla, camı ve tekerleri denetle, oyuna deneme olarak koy |
| `talimatlar/02-3d-oyun-yapimi.md` | Kalite çıtası, önce küçük parça, tek tek deneme, mekanikler, mimari, yol haritası |
| `talimatlar/03-canli-yayin-katmani.md` | Hediye/beğeni/yorumu oyuna güvenli bağlama, sahte olay paneli, paketleme, yayıncı güvenliği |
| `talimatlar/04-kalite-ve-olcum.md` | Görsel kapılar, ölçüm araçları, açılış ve donma ölçümü, hata tablosu |
| `sablonlar/` | Karar günlüğü, görev tarifi, işçi raporu, üçüncü taraf kaynak listesi |
| `araclar/inspect_model.py` | Blender ile modelin üçgen sayısını, malzemelerini, UV'lerini ve boyunu çıkaran betik |

## Bilmen gerekenler

- **Hazır model ve dokular bu depoda yok.** Kendi modelini getirirsin. İndirdiğin her modelin, dokunun ve
  sesin lisansına bak (CC0, CC-BY, MIT...). CC-BY olanlarda yapımcının adını yazman gerekir. Gerçek bir
  araba markasının modelini dağıtacaksan marka hakkı ayrıca sorun olabilir.
- **Canlı yayın köprüsü bu depoda yok; bağlantı resmî bir yol da değildir.** Talimatlar oyunun olay kapısını
  ve sahte olay panelini kurdurur; yayını oyuna bağlayan köprü programı ayrı bir iştir. TikTok canlı
  yayınının herkese açık olaylarını yalnız okuyan bağlantılar resmî API değildir; platform değişirse çalışmayı durdurabilir. Bu depo ban yememe
  garantisi vermez. Yayından önce TikTok'un güncel kurallarına bak, oyunu gerçekten oyna, sohbetle ilgilen.
- **Kimseye şifre, çerez, giriş kodu verme.** Hiçbir oyun ya da bağlantı bunlara ihtiyaç duymamalı.
- **Ajan da hata yapar.** "Bitti" dediğinde oyunu kendin aç ve dene. Talimatlar ajana da bunu söyler.

## Lisans

Bu deponun kendi içeriği, MIT lisansına bir atıf şartı eklenmiş hâliyle dağıtılır; bu yüzden standart MIT
lisansı değildir. Kullanmak, değiştirmek,
geliştirmek ve üstüne yeni iş yapmak serbesttir. Depoyu ya da ondan türeyen bir işi kendi yaptığın bir sistem
gibi sunmak yasaktır; videoda, gönderide ya da depoda paylaşırken kaynak gösterilir. Tam metin `LICENSE`
dosyasında. Canlı yayında, bu talimatlarla yaptığın oyunu oynarken kaynak yazmak gerekmez.

Hazırlayan: Furkan Cavlak · [YouTube](https://youtube.com/@furkancavlak) · [X](https://x.com/furkancavlakcom)
