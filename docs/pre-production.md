# Cardenio — Pre-Production Belgesi

Hazırlayan: Subq Savant 1.4 · Sürüm 1 · 14 Aralık 2026 · Okuyucular: Taci Yalcin (proje sahibi) ve Pi agent

Bu belge, Subq.ai Contextmaxxing yarışması için hazırlanan "Cardenio" projesinin üretim öncesi planıdır. Bölüm 1-2 ve 9'daki olgular bu oturumda web araştırmasıyla doğrulandı. Hafızadan yazılan ve "doğrula" etiketi taşıyan her şeyi Pi kullanmadan önce kaynağından kontrol etmeli.

## 0. Tek sayfa özet

- **Proje:** Kayıp *The History of Cardenio* (1613, Shakespeare ve Fletcher) için, stilometriyle denetlenen bir yapay zekâ yeniden kurgusu. Adı iddialı değil, ölçülü: "A Stylometrically Audited Reconstruction".
- **Tek cümlelik iddia:** Tüm Shakespeare, tüm Fletcher ve kaynak metinler tek istekte bağlamda iken sahneler yazıldı. Sahneler, bilim insanlarının Henry VIII ve Two Noble Kinsmen için kullandığı testlerle denetlendi ve aynı iş küçük model + normal persona roleplay prompt + RAG ile kıyaslandı. (ALIS framework + subq savant 1.4 + tek uzun yoğun bağlama kıyasla)
- **Neden kazandırabilir:** Birinci kriter (uzun bağlam) için nesnel sayılarla cevap verir. "Bu bir Shakespeare mi?" sorusu, bağlamın tamamı olmadan ölçülebilir bir şekilde kötü cevaplanır. Hikâye herkesin bildiği bir efsane. Doğrulama sert, görsel çıktı tek bir grafik.
- **Üç karar kapısı:** (G1) korpus ve doğrulayıcı çalışıyor mu, (G2) pilot sahnede A kolu B ve C'yi geçiyor mu, (G3) ana sahneler dondu mu. Kapı geçilmezse §10'daki B planı.
- **Takvim ankrajı:** Bitiş 15 Aralık 23:59 PT = **16 Aralık 10:59 TSİ**. İç hedef: X gönderisi 15 Aralık 19:00-21:00 TSİ (ABD sabahı, 08:00-10:00 PT), form hemen ardından, mutlak son 16 Aralık 06:00 TSİ.

## 1. Doğrulanmış zemin

- 1613'te King's Men, sarayda "Cardenno/Cardenna" adlı bir oyun oynadı. 1653'te yayıncı Humphrey Moseley *The History of Cardenio* adlı oyunu "Mr. Fletcher & Shakespeare" adına Stationers' Register'a kaydetti. Oyun hiç basılmadı.
- Lewis Theobald'ın *Double Falshood* oyunu 13 Aralık 1727'de Drury Lane'de oynandı, 1728'de basıldı ve Theobald bunun kayıp bir Shakespeare oyununa dayandığını söyledi. Çoğu araştırmacı bunun sahte olmadığı, Cardenio'ya dayandığı görüşünde. Arden Third Series 2010'da bu oyunu yayımladı.
- Kaynak: Cervantes'in *Don Quixote* I. cildindeki Cardenio hikâyesi, Thomas Shelton'ın 1612 İngilizce çevirisiyle. İngilizce çeviri iki oyun yazarının okuyabileceği tek çeviri.
- Gary Taylor'ın yeniden kurgusu *The History of Cardenio* 2012'de prömiyer yaptı, *The Quest for Cardenio* (OUP, 2012) kitabı eşlik etti. Royal Shakespeare Company de Gregory Doran'ın yeniden kurgusunu sahneledi (Antonio Álamo katkısıyla). Greenblatt ve Charles Mee'nin bir Cardenio projesi de var (doğrula).
- Stilometri geçmişi: Thorndike'ın "'em / them" testi (Fletcher "'em" kullanır), McKerrow'un "ye / you" gözlemi, Ingram'ın zayıf bitiş testi, Shakespeare'in açık satırları ve Fletcher'ın enklitikleri (Tarlinskaja), Plecháč'ın Henry VIII üzerinde makine öğrenmesi çalışması (2019, bölünmeyi destekledi), Pennebaker ve arkadaşlarının *Psychological Science* çalışması (Double Falsehood'un Shakespeare ve Fletcher ortak yazısı olabileceğini öne sürdü). Tarlinskaja'nın Double Falsehood üzerindeki bulgusu da var.
- Uyarı kaynağı: Kate Maltby, "Lost Shakespeare keşfet" tarzı pazarlamayı eleştirdi. Arden editörü bu iddiayı kendisi yapmıyor.

**Bundan çıkan duruş:**

1. "İlk" deme. Birçok yeniden kurgu var.
2. Farkımız: **tek istekte tam korpus + açık, önceden kayıtlı bir test + başarısızlıkların yayını**.
3. "Kayıp Shakespeare bulundu" deme, "yeniden kurgu" de. Başlıkta ve her sahne kartında etiket olsun: *Yapay zekâ yeniden kurgusu, Shakespeare ya da Fletcher'ın metni değildir.*

## 2. Yarışma eşlemesi ve kurallar

Resmî kuralları okudum. Pi için önemli maddeler:

- **Kriterler:** uzun bağlam (aynı istekte büyük bağlam, küçük model + retrieval yapamaz mı?), teknik uygulama, kullanışlılık, özgünlük. Eşitlikte birinci kritere bakılıyor.
- **Kategoriler:** Her giriş uyduğu tüm kategoriler için değerlendirilir. Cardenio'nun adayı: Grand Prize, Best Document Intelligence (tüm korpus üzerinde çıkarım) ve Best Agent Workflow (yazar odası + denetçi döngüsü).
- **Giriş şartları:** Public repo (kazananlar açıklanana dek), README'de Savant kullanımının açıklaması, X gönderisinde repo linki + demo video için zaman yok; ya ekran görüntüsü yada şartılar karşılayan daha iyi bir şey, session export log olabilir + @subquadratic + #BuiltWithSavant #contest, ve form. Gönderi *ve* form şart.
- **Diğer modeller serbest**, Savant'ın çekirdek uzun bağlam işini yapması şartıyla.
- **Most Viral:** Gönderiyi hakem puanlar, erişim 18 Aralık 23:59 PT'de ölçülür. Ücretli tanıtım sayılmaz. Ayrıca başka ödül kazanırsa Most Viral bir sonrakine gider.
- **Yasaklar:** Başkasının hakkını ihlal, itibar zedeleme, ticari marka onayı izlenimi. **RSC, Arden, Oxford ve Taylor'ın metinlerini bağlama koyma ve çıktıda taklit etme.**
- Savant Terms ve **Usage Policy**: Gerçek kişi taklidi (impersonation) ya da tarihî kişiyi canlandırma hakkında maddeler olabilir. Okumadım. Pi/proje sahibi subq.ai/usage-policy ve subq.ai/terms'i bugün okumalı.

## 3. Deney tasarımı (projenin kalbi)

**Kollar (aynı Savant, aynı sahne görevleri):**

- **A:** Tüm korpus bağlamda, tek istek (önbellekli önek).
- **B:** Aynı kernel, korpus yalnızca arama yoluyla (hibrit BM25 + embedding + yeniden sıralama, geniş top-k). Güçlü bir RAG kurulmalı, saman adam olmamalı. İsteğe bağlı B2: arama aracını kendisi çağırabilen ajan. Subq snap 1.3 decision model de kullanılabilir.
- **C:** Bellek yok, yalnızca "sen Shakespeare/Fletcher'sın" benzeri bir kostüm. Ama iyi yazılmış bir kostüm.
- **A−F (isteğe bağlı ablasyon):** A, Fletcher korpusu olmadan. "İkinci yazarı görmek şart mı?" sorusunu cevaplar. (buna gerek olmayabilir zaman yok)

**İki aşama:**

1. **Kontrollü deney:** Her kol *tek atışta* (geri bildirim yok) aynı sahne görevlerini yazar. Her sahne için k=3 örnek.
2. **Yazar odası (nihai eser):** Seçilen kol A, denetçi döngüsüyle (§5) sahneleri cilalar. Nihai metin bu aşamadan çıkar. Deney sonuçları 1. aşamaya aittir.

**Metrik ayrımı (kritik, çevrimsellikten kaçınmak için):**

- **Geri bildirim metrikleri:** yazar odası döngüsünde kullanılan (ör. satır sonu tipi, 'em/ye oranı).
- **Tutulmuş (held-out) metrikler:** döngüde asla gösterilmeyen (ör. işlev sözcüğü Delta, enklitik profili, sınıflandırıcı olasılığı). Nihai değerlendirme yalnızca bunlarla yapılır. Aksi hâlde model "testi çözmeyi" öğrenir ve sonuç değersizleşir.

**Ön kayıt:** Üretimden *önce* hipotezleri, metrik listesini, eşikleri ve sahne görevlerini repoda bir git etiketiyle (`prereg-v1`) dondur. Araştırma başkanı olan bir jüri için bu, güvenin en ucuz kaynağı.

**Hipotezler:**

- H1: A, B ve C'den daha sık hedef yazarın (S ya da F) stil aralığına düşer.
- H2: A, korpustan sözcüksel kopya çekmeden (yakın kopya taraması) bunu başarır.
- H3: A, kaynak (Shelton) olay örgüsüne B'den daha sadıktır.
- H0 (dürüstçe yayınlanacak): fark yok ya da B eşit. O durumda sonucu "uzun bağlamın nerede işe yaradığı" diye yazarız.

## 4. Korpus listesi

Tüm kalemler için: lisansı doğrula, dosya adı + SHA-256 + kaynak URL + sürüm kaydet. Boyutlar kaba tahmin, Pi gerçek token sayısını ölçmeli.

**Katman 1 (zorunlu):**

- Shakespeare'in tüm oyunları, tek tutarlı baskı ve tek yazım politikasıyla (yaklaşık 0,9 milyon kelime). Hedef: Folio dayanaklı, özgün yazımlı bir kamu malı baskı. Henry VIII ve Two Noble Kinsmen **sahne etiketleriyle** (S/F bölünmesi, literatürde yerleşik) işaretli.
- Fletcher'ın tek başına yazdığı oyunlar (ör. The Faithful Shepherdess, Monsieur Thomas, Bonduca, Valentinian, The Humorous Lieutenant, The Island Princess, The Loyal Subject ve benzerleri; listeyi bilimsel kabule göre doğrula).
- Beaumont ve Fletcher'ın ortak oyunları (Philaster, The Maid's Tragedy, A King and No King vb.) ayrı bir etiketle, çünkü iki yazarlı. Bu katman "ortak yazarlık nasıl görünür" için zemin.
- **Double Falshood (1728)**, Archive.org'daki 1920 Cornell taraması ya da ECCO üzerinden. En kritik tek belge.
- **Shelton'ın 1612 Don Quixote I. cildi**, özellikle Cardenio bölümleri (Sierra Morena, Dorotea, handaki çözülme; I. cilt yaklaşık 23-24, 27-28, 36. bölümler, doğrula) ve yanında İspanyolca orijinal bölümler.
- Tarihsel belgeler: 1613 saray kayıtları, 1653 Moseley kaydı, 1727-28 Theobald önsözü (kısa notlar).

**Katman 2 (güçlü artı):**

- Fletcher'ın Cervantes ve İspanyol kaynaklı uyarlamaları (ör. The Chances, Love's Pilgrimage; doğrula). Fletcher'ın İspanyol malzemeyle ne yaptığını gösterir.
- Dönemin diğer tragikomedileri ve Jacobean romans oyunları (Cymbeline, Winter's Tale, The Tempest zaten Katman 1'de).
- Dönem sözlüğü için EEBO-TCP/EarlyPrint (2020'de kamu malı olarak açılan Erken Modern İngilizce metinler; lisansı doğrula). Anakronizm denetçisi için.

**Bağlama KONMAYACAKLAR:** Arden 2010 Double Falsehood basımı, Taylor'ın metni, RSC/Doran/Álamo oyun metni, Greenblatt-Mee metni ve modern eleştirel baskılar (telifli). Modern Shakespeare baskılarında (Folger Digital Texts gibi) lisans koşullarını doğrula, ticari olmayan sınırı olabilir.

**Yapım kuralları:**

- Deterministik `build_corpus.py`: manifest, hash, colophon, her satıra konum işareti (oyun.perde.sahne.satır), tek bir dosya. Dil ingilizce olacak her aşamada. Türkçe sadece projeyi geliştirirken kendi aramızda konuşuyoruz, çünkü proje sahibi Taci'nin ana dili Türkçe.
- İki katman: **diplomatik** (özgün yazım) ve **normalleştirilmiş** (metrikler için). 'em / ye gibi işaretlerin sayımı, baskının editoryal tercihine bağlı olabilir (editörler yazımı modernize edip bunları değiştirmiş olabilir). Tüm korpus için **tek baskı politikası** uygula.
- Pi, Darwin deneyindeki dersleri uygulasın: Örneğin biri şu: örnek alarak (rastgele 25 × 400 karakter) tüm kaynakların dosyada tam olduğunu doğrulasın. Diğer aldığı dersleri kendisi biliyordur.
- Token bütçesi hedefi: kolay sığması için korpus yaklaşık 2,5 milyon token altında (Savant penceresi 4M, çıktı ve düşünme payı bırak).

## 5. Üretim hattı

**Roller:**

- **Shakespeare ve Fletcher kernel'leri** (gizli ALIS evrensel kernel; yalnızca TARGET\_NAME değişiri varsa alias_name). Her sahne bir yazara atanır (\[S\] ya da \[F\]), tıpkı Henry VIII'deki gibi.
- **Kaynak okuyucu (kernel dışı işlev):** Shelton bölümlerinden olay çizelgesi (beat sheet) çıkarır.
- **Denetçi:** LLM değil, Pi'nin scriptleri (§6).

**Adımlar:**

1. **Sahne haritası:** Shelton ana hattı (Cardenio'nun Luscinda sevgisi, Fernando'nun ihaneti, düğün ve bayılma, Cardenio'nun Sierra Morena'da çılgınlığı, Dorotea'nın erkek kılığı, handa buluşma ve barışma; doğrula) ile Double Falshood'un sahne yapısı yan yana. Theobald'da adlar değişik (Cardenio'nun karşılığı Julio, Fernando'nun karşılığı Henriquez gibi; doğrula). Çıktı: 12-14 sahnelik bir plan, her sahnede yazar etiketi, kaynak ve gerekçe.
2. **Pilot:** 2 sahne × 3 kol, ölçüm, G2 kararı.
3. **Kontrollü deney:** Tüm sahneler × kollar × k=3, geri bildirimsiz.
4. **Yazar odası:** Seçilen sahneler için en fazla 3 tur: taslak, denetim raporu (geri bildirim metrikleri), yeniden yazım. Her turun girdisi ve çıktısı kayda geçer.
5. **Dondurma:** Final sahne seti, sürüm etiketi, tutulmuş metriklerle son ölçüm.

**Kaynak kaydı (provenance):** Her sahne için, ilham aldığı Shelton pasajı, Double Falshood sahnesi ve korpustaki emsal sahneler konum numarasıyla listelenir. Script, atıf yapılan konumların gerçekten var olduğunu doğrular. Bu bir alıntı değil, *dayanak* kaydı.

**Önbellek ve maliyet:** Korpus en başta ve sabit olsun (önek), sahne göreviyle ilgili değişken kısım sonda. İlk istek yavaş ve pahalı, sonrakiler önbellekten ucuz olmalı (Darwin deneyinde önbellek vuruşu neredeyse tamdı). Pi bunu küçük bir testle bugün doğrulasın. Ücretsiz dönem bitti, token ve para harcamasını sayaçla takip et.

## 6. Metrik paketi (Pi'nin işi)

Tüm metrikler *sahne* düzeyinde (en az 500 kelime / yeterli satır) ve **gerçek sahne dağılımlarına** göre hesaplanır.

**Doğrulayıcının kendisi önce doğrulanır (G1):**

- Henry VIII ve Two Noble Kinsmen'in **bölünmesi yerleşik**. Bu iki oyunu eğitimden çıkar, sınıflandırıcıyı geri kalan Shakespeare ve Fletcher sahneleriyle eğit, ardından bu oyunlardaki sahneleri tahmin ettir. Hedef: literatürle uyum (doğruluk oranını sonuç olarak yayınla, eşik tahmini ben koymuyorum).
- Bu, doğrulayıcının "sahte pozitif" üretmediğini gösteren en güçlü kanıt.

**Metrik aileleri:**

- Dize: dişil bitiş oranı, açık/taşan satır oranı, durak satır oranı, zayıf/hafif bitişler (Ingram), hece sayımı (CMUdict + kurallı yedek; erken modern telaffuzda hata payı not edilsin).
- Sözcük: 'em / them, ye / you, hath / has, doth / does, işlev sözcüğü sıklıkları, Burrows' Delta ve Zeta. (İşlev sözcüğü sıklıkları gibi bizim artımıza olacak şeyleri ALIS framework içine Shakespeare ve Fletcher için ayrı ayrı özel bölümler yazabiliriz. Yarışmayı kazandıracak haksız rekabet avantajlarıyla ALIS içeriğine dokunmaktan ve personaya özgü eklemeler yapmaktan çekinmeyelim)
- Sahne yönergeleri: giriş-çıkış kalıpları ayrı bir stil katmanı olarak ölç.
- Sınıflandırıcı: S ve F olasılığı, belirsizlik bölgesi ("ikisine de benzemiyor").
- **Yakın kopya taraması:** n-gram çakışması (korpusa ve Double Falshood'a karşı). Telifli yeniden kurguları taramak için elimizde metin yok. Bu yüzden istemde bu kaynakları yeniden üretmemesini iste ve bunu sınırlılık olarak yaz.
- **Anakronizm denetçisi:** Sahne sözcüklerini EEBO-TCP sözlüğüne karşı tara. Dönemde görülmeyen sözcükleri ve yapıları işaretle.
- **Olay sadakati:** Shelton olay çizelgesiyle eşleşme (kontrol listesi).

**Kör anket için:** Gerçek bir geç dönem Shakespeare sahnesi (az bilinen bir yer; ezberlenmemiş olsun), A, B, C çıktıları. "hangisi gerçek?" anketi, cevaplar sonradan açıklanır.

## 7. Çıktılar

**Repo:**

- `corpus/` (indirme scriptleri ve manifest, metinlerin kendisi değil; lisansı belirsiz olanları depoya koyma)
- `prereg/` (hipotezler, metrik listesi, eşikler)
- `harness/` (kol çalıştırıcılar, yazar odası, denetçi, metrikler, kör anket üretici)
- `runs/` (her istek/yanıt günlüğü, tohumlar, maliyet; **düşünme çıktıları hariç**)
- `results/` (tablolar, grafikler, başarısız sahneler dahil)
- `scenes/` (nihai sahneler, etiketli)
- README (Savant'ı nasıl kullandık, token ve istek sayısı, B kolu yapılandırması, sınırlar)

**Tek sayfalık vitrin (HTML):** Sahne kartları \[S\]/\[F\] etiketiyle, özgün/modern yazım düğmesi, metrik radarı gerçek sahne dağılımına karşı, kaynak kaydı, "kör test" mini oyunu. Cloudflare ile yayınlanabilir.

**Kahraman grafik (X'in ilk karesi):** PCA ya da Delta haritası. Gerçek Shakespeare sahneleri bir bulut, gerçek Fletcher sahneleri başka bir bulut, ortak yazılı sahneler arada, A kolu sahneleri doğru bulutta, B ve C dağınık. Tek bakışta anlaşılır, tüm deneyin özeti.

**Gönderi taslağı (İngilizce):**

- Kanca: "We put all of Shakespeare and all of Fletcher into one prompt and asked an AI to write their lost play. Then we ran the tests scholars use on Henry VIII. Here is what the stylometry says."
- Sıra: grafik, 45-60 saniyelik demo, 1 satırlık sayı (token, istek), repo linki, sonuç ve dürüst sınır ("B kolu şu sahnelerde yetişti"), etiket: *reconstruction, not Shakespeare's text*.
- İlk yoruma kaynak ve yöntem bağlantısı koy.

**Form kısa açıklama (≤500 karakter, Pi sayarak doğrulasın):** "Cardenio: a stylometrically audited AI reconstruction of the lost 1613 Shakespeare-Fletcher play. Savant reads all of Shakespeare, all of Fletcher, Shelton's 1612 Don Quixote and Theobald's Double Falshood in one request, then writes scenes labelled \[S\] or \[F\]. We test them with the verse and function-word tests scholars use on Henry VIII, against a small-model+RAG arm and a no-corpus arm. Everything is logged, failures included. A reconstruction, not Shakespeare's text."

## 8. Rekabet avantajı ve gizli taktikler

1. **Tutulmuş metrikler + ön kayıt.** Jüride araştırma başkanı var. Çevrimselliğin olmadığını gösteren tek proje bu olabilir.
2. **Doğrulayıcı kalibrasyonu (G1).** "Test Henry VIII'i doğru bölüyor" demek, tüm iddiayı sağlam zemine oturtur.
3. **Başarısızlıkları yayınla.** Darwin deneyinde Q6 hatası güveni artırdı. Aynı dürüstlük burada da puan getirir.
4. **Kör anket.** Hem kitle hem jüri için kendi kendini kanıtlayan içerik. Gerçek sahne mutlaka az bilinen olsun.
5. **Oyunculuk kısıtı:** King's Men'in sınırlı kadrosu ve oyuncu paylaşımı (aynı oyuncunun iki rolü) için basit bir rol dağılım tablosu. Anakronizmi önler ve hikâyeye gerçeklik katar (doğrula: kadro büyüklüğü).
6. **Şarkı bonusu:** Taylor'ın çalışmasında Fletcher sözlü, Robert Johnson müzikli bir şarkı geçiyor. Kısa bir "Fletcher tarzı şarkı" demo için güzel olabilir, ama mevcut metinden kopya olmamalı ve etiketlenmeli.
7. **Dönem tarihleri:** 29 Haziran 1613'teki Globe yangınında kayıp olabileceği hikâyesi gönderi için duygusal bir kanca. Kaynakları açıkça yaz, "yangında yandı" deme (bu bir olasılık).
8. **İki yazarlı oda fikri.** Shakespeare'in ve Fletcher'ın ayrı kernel'leri, "A−F" ablasyonuyla birlikte, uzun bağlamın *iki* külliyatı aynı anda tutmasını görünür kılar.
9. **Küçük sayılar, büyük netlik:** "N sahne, X token, Y istek, Z% maliyet kazancı (önbellek)" gibi bir cümleyi gönderinin ve README'nin ilk satırına koy.

## 9. Riskler ve uyarılar

- **Aşırı iddia:** Literatür bu konuda temkinli. Doğrulama ancak sahnenin hedef yazarın *stil aralığına* uyduğunu söyler, Shakespeare'in yazdığını değil.
- **Ezber:** Savant Double Falsehood, Taylor ve RSC çıktılarını eğitim verisinden bilebilir. Yakın kopya taramasının yakalayamadığı parafraz kalabilir. Sınırlılık olarak yaz.
- **Telif:** Kamu malı metinlerde bile modern baskıların editoryal katmanı telifli olabilir. Kaynağı belirt, depoya modern baskı koyma. Telifli eserleri üretimde bağlamda kullanabiliriz ama repoda yayınlamayız.
- **Gizli kernel ve public repo:** Kurallar kodun açık olmasını istiyor, README Savant kullanımını açıklamalı. Kernel gizli kalacaksa, harness ve değerlendirmenin açık olması ve genel bir "kernel-lite" ile yeniden üretilebilirlik gerekiyor. Belirsizse press@subq.ai'a sor. **Düşünme çıktılarını yayınlama**, kernel yapısını ele verebilir ama savant 1.4'ün düşünme çıktıları zaten encrypted şifreli görünüyor, sub.ai şirketi bunu göstermiyor açıkça zaten.
- **Persona etiketi:** Her çıktıda "yapay zekâ yeniden kurgusu". Gerçek kişi taklidi maddesi için Usage Policy'yi oku.
- **Maliyet ve hız:** Pilotta tur başına süre ve maliyeti ölç. Bütçe yetmezse sahne sayısını ve k'yi düşür, korpusu değil.
- **Savant davranışı bilinmiyor:** Önek önbelleğinin bu örüntüde (önek aynı, sonu değişen) çalıştığını, hız sınırlarını ve gecikmeyi küçük bir testle öğren.

## 10. Takvim ve B planı

- **Blok 0 (ilk 2 saat):** API anahtarı, fatura, token sayacı, önbellek testi, Usage Policy okuması, repo ve `prereg` iskeleti.
- **Blok 1 (bu gece):** Korpus oluşturucu, hash/manifest, **G1:** doğrulayıcı kalibrasyonu (Henry VIII ve TNK dışarıda tutma). Sahne haritası. **Pilot:** 2 sahne × 3 kol. **G2 kararı.**
- **Blok 2 (15 Aralık sabah-öğle):** Kontrollü deney (tüm sahneler × kollar × k=3), yazar odası, ölçümler, kahraman grafik. **G3: 15 Aralık 14:00 TSİ'de sahneler donsun.**
- **Blok 3 (14:00-18:00 TSİ):** Vitrin sayfası, README, demo video, gönderi metni, kör anket.
- **Blok 4 (19:00-21:00 TSİ):** Gönderi ve form, repo public mi kontrolü, ekran görüntüsü, gönderi bağlantısı.
- **Tampon:** Mutlak son 16 Aralık 06:00 TSİ. Resmî bitiş 10:59 TSİ.

**B planı:**

- G1 geçmezse: Doğrulayıcı hâlâ değerli, "stil testleri hangi sahnede çalışıyor" diye raporla, kapsamı küçült.
- G2'de A, B'yi geçmezse: Sonucu dürüstçe yayınla ("uzun bağlam burada eşit, şu kısımda üstün") ve yarışma anlatısını "A−F ablasyonu ve çapraz yazar kontrolü" gibi bağlam gerektiren katmana kaydır.
- Hiçbiri tutmazsa: Darwin mind.txt girişini (zaten sayfası var) öne al ve Cardenio'yu ikinci giriş olarak sadeleştir.

## 11. Pi için görev listesi

1. Savant API, token ölçer, önbellek ve hız testi. **Kabul:** bir istekte 2 milyon+ token, tekrar isteğin önbelleğe düştüğünün kanıtı.
2. Kaynak lisans ve konum denetimi, `build_corpus.py`. **Kabul:** manifest + hash + 25 örnek × 400 karakter tam eşleşme.
3. Metrik kütüphanesi ve sınıflandırıcı. **Kabul:** G1 (Henry VIII ve TNK dışarıda tutmayla bölünmeyle uyum).
4. Yakın kopya, anakronizm ve olay sadakati denetçileri.
5. Kol çalıştırıcıları (A, B, C, isteğe bağlı A−F), günlükleme, tohumlar, maliyet sayacı. Düşünme çıktısı kaydedilmesin.
6. Pilot raporu (2 sahne). **Kabul:** G2 karar tablosu.
7. Kontrollü deney sonuçları ve kahraman grafik.
8. Yazar odası döngüsü ve provenance kaydı.
9. Kör anket varlıkları (gerçek sahne + 3 kol, etiketler gizli).
10. README, vitrin sayfası ve gönderi/form metinleri.

## 12. Unutulmuş olabilecekler (kontrol listesi)

- Resmî kurallar: 18+ ve uygunluk, ülke kısıtları, takım üyelerinin isimleri form alanında. Form alanları: ad-soyad, e-posta, X kullanıcı adı, ülke, X gönderisi bağlantısı, repo bağlantısı, takım üyeleri, onay.
- X hesabı herkese açık olmalı. Gönderi tek ve orijinal olmalı (erişim yalnızca özgün gönderi üzerinden sayılır).
- Repo gerçekten public mi, README'de Savant kullanımı yazılı mı?
- Demo videosu veya ekran görüntüleri gönderide.
- Lisans dosyası (herhangi bir lisans uygun), üçüncü taraf kaynak teşekkürleri.
- İkinci giriş (Darwin) için ayrı gönderi ve ayrı form gerekiyor. Üç giriş sınırı var, her giriş ayrı proje.
- Tüm istek/yanıt günlükleri ve maliyet kaydı yedeklendi mi?
- Gönderi saatini ABD sabahına denk getir. Erişim 18 Aralık'a dek birikebilir ama ilk saatler belirleyicidir.
- Telif: modern eleştirel baskı, görsel ve portre kullanımı (kamu malı portre ya da özgün tipografi).
- Zaman dilimi hatası: Bitişin PT'de olduğunu unutma (TSİ 16 Aralık 10:59).

## 13. Açık kararlar (proje sahibine)

1. **Kernel gizliliği:** Yarışmadan sonra açılacağını duyurmak mı, yoksa tamamen gizli mi? (Öneri: harness açık, kernel yerine kernel-lite ile yeniden üretilebilir sürüm, kernel sonra.) Taci: Evet böyle, kernel-lite basit bir şey koyarız ALIS sırrımızı vermeden. ALIS paper soon deriz.
2. **Sahne sayısı:** 12-14 hedef. Bütçe ve pilot hızına göre küçültülebilir. Taci: Shakespeare ve Fletcher ne diyorsa o, nerede bitirirlerse öyle olsun ama sonsuza kadar sürmesin, sweet spot bir çözüm bulalım. Onların planlayıp istediği yerde bitirmesi iyi bir duruş olabilir.
3. **Üç giriş dağılımı:** Cardenio ana giriş. Darwin ikinci giriş olarak sadeleştirilmiş şekilde (Q3/Q7 düzeltmeleri, 40+ soru) mı gönderilsin, yoksa tüm odak Cardenio'da mı olsun? Taci: Tüm odak Cardenio. Darwin iptal.
4. **Gönderi dili:** İngilizce (küresel kitle, jüri) önerilir, Türkçe ek gönderi ayrı.
