# Konuşma metni

Sunumun notlarından alındı. Hedef süre 5 dakika: 9 slayt anlatılır, sonda kaynakça var.

## 1. Yangının önünde nereyi temizlemeli?

Merhaba hocam. Projemin sorusu şu: bir orman yangını yayılırken, önünde nereyi temizlersek en az yer yanar? Arkadaki yangını kendi modelim FC-NCA hesaplıyor. Harfler temizlenmiş hücreler; orada yakıt yok, o yüzden model onları yakamıyor.

## 2. 120 hücre temizleyebiliriz. Hangilerini?

Orman küçük karelerden, yani hücrelerden oluşuyor. Solda yangın yeni başlamış. Hiçbir şey yapmazsak ortadaki siyah alanın tamamı yanıyor. Ama elimizde bir bütçe var: 120 hücrede, yani ormanın yüzde 3’ünde, ot ve çalıyı azaltabiliyoruz. Sağda beyaz hücreler temizlenmiş; aynı yangın, yanan alan yüzde 46 daha küçük. Bütün iş, bu 120 hücreyi nereye koyacağımızı bulmak.

## 3. 4.000 planı bir modele soruyoruz

Peki doğru yeri nasıl buluyoruz? Bir arama programımız var; 4.000 farklı plan deniyor. Gerçekçi simülatörler bu kadar deneme için pahalı, o yüzden her planı öğrenilmiş bir modele, yani simülatörün yangınlarıyla eğitilmiş bir sinir ağına soruyoruz: bununla yanan alan ne kadar azalır? Ekrandaki planı benim modelim FC-NCA seçti. Benim simülatörlerim yangını adım adım yürüten iki basit program; biri modelimle aynı yanma kuralını kullanıyor, diğeri farklı bir kural. Gerçekçi bir simülatörün yerini tam tutmuyorlar, tek tutuşma noktası ve sabit hava var; ama seçilen planın gerçekte ne verdiğini ölçebiliyorum. Program tahmini en iyi olan planı seçiyor. Bu da bir risk doğuruyor: model bir planı çok iyi sanıyorsa, program gidip tam o planı seçer. Plan aslında iyi değilse yanlış yer temizlenir ve sadece modele bakan biri bunu fark etmez.

## 4. Modellerin yanılgısı biliniyor, planlamaya etkisi ölçülmemiş

Önceki çalışmalarda iki yarım parça var. Matei ve arkadaşları planı bir modelle arıyor ve planın iyi olup olmadığını yine aynı modele soruyor; aramanın modelin hatasını bulabileceğini kendileri yazıyor ama ölçmüyorlar. Abdelwahed ve arkadaşları modeli simülatörle karşılaştırıyor: model yüzde 88 azalma tahmin ediyor, simülatörde yüzde 72 çıkıyor. Yani modeller gerçekten yanılıyor. Ama onlar hazır planlara bakıyor, plan aramıyor. Bazı çalışmalar en sondaki planı simülatörde kontrol ediyor, ama tek bir modelle; hangi modelin daha az yanılttığını ölçmüyorlar. Ben altı modelin seçtiği planları aynı simülatörde karşılaştırdım.

## 5. Her hücrede aynı küçük ağ çalışıyor

Önce modeli kurdum: FC-NCA, yani yakıtı koruyan nöral hücresel otomat. Harita hücrelerden oluşuyor ve her hücrede aynı küçük sinir ağı çalışıyor. Her hücre 12 değer taşıyor: yükselti, rüzgârın iki bileşeni, nem, ateş, yakıt ve ağın kendi hafızası olan 6 gizli değer. Hücre bunlara ve komşularına dört sabit filtreyle bakıyor: birim, Sobel x, Sobel y ve Laplace; yani kendisi, iki yöndeki eğim ve komşulardan farkı. Bunlara sekiz öğrenilen filtre ekledim; her biri bir komşu yönünden başlıyor ve ateşin hangi yönden geldiğini yakalıyor. Böylece her hücrede 56 sayı oluyor. Ağ bunları 128 ve 64 nöronluk iki katmandan geçirip iki oran veriyor: yakıtın ne kadarı yanacak, ateşin ne kadarı sönecek; bir de hafızasını güncelliyor. Son kutuda yangının kuralları var: yanan yakıt eksilir, geri gelmez, komşusunda ateş olmayan hücre tutuşmaz. Bunları ağ öğrenmiyor, modelin içine ben koydum. Modeli simülatörün yangınlarıyla eğittim: model kendi kendine 16 adıma kadar ilerliyor ve simülatörle karşılaştırılıyor. Bu adım tekrarlandıkça yangın haritada ilerliyor. Kuralları ve 8 filtreyi ayrı ayrı da denedim: tek başına hiçbiri yetmiyor, en düşük kayıp ikisi birlikteyken.

## 6. Modeller simülatör yangınlarıyla eğitildi, uydu verisinde de denendi

Modelleri iki tür veriyle çalıştım. Asıl veri, simülatörlerimin ürettiği yangınlar: her biri 256 eğitim yangını üretiyor, planlama da bunlardan ayrı senaryolarda. Gerçek bir yangında bir planın sonucunu ölçemeyiz, bu yüzden planlama burada. Modeli gerçek uydu verisinde de denedim: WildfireSpreadTS, ABD’deki yangınların günlük uydu görüntüleri. Beş gün ileriyi tahmin etmede FC-NCA, çok daha büyük U-Net ile aynı başarıyı verdi.

## 7. Yangını en çok küçülten planları FC-NCA seçti

Sonra aramayı altı farklı modelle yaptım ve seçilen her planı simülatörde uyguladım. Çubuklar, o planla yanan alanın yüzde kaç azaldığını gösteriyor; uzun olan iyi. En üstteki, aramayı doğrudan simülatörle yapsaydık alacağımız sonuç. Modeller içinde ona en çok yaklaşan FC-NCA. İkinci simülatörün yanma kuralı farklı, orada da önde. Model kullanmadan basit bir kural da denedim: rüzgâr yangını hangi yöne itiyorsa, o yönde ateşin 5 hücre önüne, rüzgâra dik bir şerit çektim. Bununla yüzde 19’da kalıyoruz. Başta gösterdiğim planı da FC-NCA seçmişti: yüzde 47 azalma tahmin etti, yüzde 46 oldu. Fark birinci simülatörde beş rakibin dördüne, ikincide ikisine karşı istatistiksel olarak anlamlı.

## 8. Kalan hatayı ispatla sıfırladım, planlar kötüleşti

FC-NCA’nın bir hatası kalmıştı. Siyah kareler, modelin “otu azaltırsan yangın büyür” dediği planlar; bu neredeyse hiçbir zaman doğru değil. U-Net yüz planın 44’ünde böyle diyor, FC-NCA üç dördünde. Bunu söylemesi imkânsız olan ikinci bir model kurdum ve ispatladım: sağdaki tertemiz. Ama planları iyileşmedi, kötüleşti. Çünkü ispat sadece yönü garanti ediyor: temizlik zarar vermez. Ne kadar fayda ettiğini garanti etmiyor ve bu model faydayı küçük tahmin ediyor. Fark inceltmeden geliyor: yangın şeridinde garantili model FC-NCA’dan bile iyi, ama yakıtın bir kısmı kaldığında yanmanın ne kadar azalacağını küçük tahmin ediyor. Deneyden önce kayda geçirdiğim beklenti, ters tepki veremeyen modelin daha iyi plan çıkaracağıydı; deney bunu desteklemedi.

## 9. Seçilen planı uygulayıp sonucuna baktım

Farkım, seçilen planı uygulayıp sonucuna bakmam. Programa üç kat fazla plan denettim. Kuralsız modelde tahmin yükseldi ama sonuç yükselmedi: başta söylediğim risk gerçekleşti, program modelin hatasını buldu. FC-NCA’da tahmin de sonuç da birlikte yükseldi. Sadece modele baksaydım ikisi de başarılı görünecekti. İkinci farkım model: küçük ve yangının kuralları içinde. Üçüncüsü ispat: temizliğin zarar vermeyeceğini garanti eden, bildiğim kadarıyla ilk öğrenilmiş yangın modeli. Teşekkür ederim, sorularınızı alabilirim.

## 10. Kaynakça

Soru-cevap sırasında bu slayt açık kalır.
