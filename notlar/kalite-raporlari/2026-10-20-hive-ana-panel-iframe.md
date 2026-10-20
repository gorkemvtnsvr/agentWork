# Kalite raporu: Hive Mind ana panel (iframe + ikinci yerel sunucu) — 2026-10-20

KARAR: ONAY
Kritik (commit'i engeller): yok.
Önemli (yakında düzelt):
- ofis/arayuz/ofis.js:4049 message dinleyicisi yalnız `e.source` denetliyor; `e.origin === new URL(hiveCerceve.src).origin` eklenmeli (iframe başka adrese gezinirse kaynak yine eşleşir). Bugün panel.js'te gezinme yolu yok (innerHTML/href/location ataması yok), bu yüzden kritik değil.
- ofis/arayuz/ofis.js:3988 (hivePostala) ve hiveMind/panel/arayuz/panel.js:764 (ustePostala) `postMessage(..., "*")`: hedef origin sabitlenmeli (pano/akış verisi yalnız beklenen origin'e gitsin).
Öneri:
- hive_kopru.py ve gömülü kip için test yok (kapı kapalıyken HiveSohbeti yöntemleri, izinsiz ad reddi); test-muhendisi oturum sonunda eklesin.
- ofis/ofis.py:136 bottle.static_file abspath kullanır, realpath değil: arayuz/ altına sembolik bağlantı konmamalı (şu an yok, kontrol edildi).
Uygun: Sunucu pywebview/bottle varsayılanıyla yalnız 127.0.0.1, rastgele port; kök yalnız hiveMind/panel/arayuz (index/css/js/sprite, sır yok); `..`/%2e/ters eğik çizgi static_file kök denetimiyle 403; ikinci sunucunun js_api uç noktasına bağlı pencere yok. Kötü site köprüye ulaşamaz (köprü yalnız ofis penceresinin pywebview API'si; postMessage için pencere referansı gerekir). İzinli 12 ad + `hive_` öneki + tek argüman; kapı kapalıyken _hive_cagir/HiveSohbeti._kapi çekirdeğe dokunmuyor, öneri dosyası da kapıdan sonra okunuyor. suzulmus_ortam ortak.subprocess üzerinden claude oturumlarına uygulanıyor (MCP alt süreci miras alır); .env yalnız mevcut suzulmus_ortam'da dotenv_values ile ad listesi için okunuyor (yeni değil). Çekirdek yalıtımı sys.modules/sys.path'i geri koyuyor; fonksiyon içi import yok. Hive yoksa ofis eski davranışla açılıyor (hiveYok). Anayasa 1-8 ihlali yok, Türkçe uyumlu. betikler/gorsel_uret.py kapsam dışı, eklenmemeli.
