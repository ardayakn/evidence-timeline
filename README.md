# Evidence Timeline

Dosya toplama, hash doğrulama ve zaman çizelgesi.

![Çalışan uygulama ekranı](screenshot.jpg)

Açıkça seçilen düzenli dosyaları kopyalar, SHA-256 manifesti üretir, toplamayı tamamladıktan sonra hedefe taşır. verify.py değişiklik ve eksik dosya bulur; arayüz manifestteki kaynak zamanlarını sıralar.

## Başlatma

Python 3.9+ ve standart kitaplık yeterli. Web arayüzü için terminalde aşağıdaki komutu çalıştırın ve yazdırılan loopback adresini açın.

```sh
python3 web.py --port 8816
```

Analiz arayüzü `python3 web.py --port 8812` ile de açılır. “Örnek veriyi yükle” ardından “İncele” düğmesiyle baştan sona çalışır. JSON dosyası yüklenebilir; rapor JSON olarak indirilebilir veya yazdırılabilir. Web arayüzü sınırı 2 MB'dır.

## Doğrulama

```sh
python3 -m unittest discover -v
python3 verify.py evidence
```

Bu sürümde 5 otomatik test geçti. Tarayıcıda örnek girdi, analiz ve sonuç görüntüleme akışı doğrulandı. Testler yerel ortamda çalıştırıldı; uzaktaki CI sonucu ayrıca Actions sekmesinde görülmelidir.

## Kullanım örnekleri ve sonuçlar

```sh
python3 collect.py --destination evidence example.log export.csv
python3 verify.py evidence
python3 verify.py evidence --manifest-sha256 KNOWN_TRUSTED_HASH
```

Var olan hedef reddedilir. Sembolik bağlantılar toplanmaz. Dosya okunurken içerik metadatası değişirse toplama durur. Toplanmış dosyanın değiştirilmesi integrity_mismatch olarak raporlanır. `scenario.py` sentetik olay dosyalarını üretir, toplar, doğrular ve bir dosyayı değiştirerek alarmı gösterir.

## Güven sınırı

Dosya zamanı kimin işlem yaptığını kanıtlamaz. Manifestin güvenilirliği ayrı korunmalıdır. --manifest-sha256 bilinen güvenilir özeti kontrol eder. Kaynak dizinin yerelde kullanıcı kontrolünde olduğu varsayılır; canlı OS veya disk imajı edinimi yapılmaz.

## Geliştirme notu

Aralık 2026'da portföy için geliştirildi. Örnekler sentetiktir. MIT lisansı bu bağımsız çalışma koduna uygulanır.
