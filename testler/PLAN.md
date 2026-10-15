# Test planı (2026-10-12, ilk tur)

- guvenlik.py: gizli HTML/Unicode temizliği, enjeksiyon kalıpları ve yanlış pozitifler, kimlik doğrulama, sarmalama, etkinlik_dogrula.
- mail_cek.py: baslangic_ani (2026-10-05 tabanı), kovala, govdeyi_hazirla, mail_olustur, gmail_cek başlık sahteciliği (mock).
- davet_ayikla.py: ics_zaman, ics_coz, main (geçici veri).
- takvim_ekle.py: anahtar_uret, bitis_hesapla, zaman_alani, main --deneme (Google çağrısı yasak, mock).
- telegram_bot.py: mesaj bölme, chat_id süzgeci, "ekle N" onayı (requests mock).
- haber_cek.py: rss_cek, sayfa_cek, hf_cek, main (requests mock, geçici veri).
- brifing_olustur.py: sahte veriyle çıktı, şüpheli gövde sızıntısı.
- token_kullanim.py: sahte jsonl.
- Ağ: yalnızca `haber_cek.py --deneme`. mail_cek/takvim_ekle gerçek hesapla çalıştırılmaz.

# Test planı (2026-10-13)
- talimat_sinifi, mail_cek/posta_hazirla talimat alanı, telegram U+2063 bölme, brifing (söz/rutin/takvim_bugun mock/mail_bolumu/refleks), butunluk (geçici KOK), sabah_rutini statik.

# Test planı (2026-10-13 akşam)
- telegram_kapi (özet/kimlik/oturum/kilit), telegram_dinleyici (niyet_coz, mesaj_isle, izinler, claude_calistir stdin, aktiflik), telegram_bot (topla/gorev_tarihi),
  butunluk (depo, HARIC), brifing gundem_numarala, olay_kancasi, ofis Kopru (Popen mock), bolmeler.json <-> sabah_rutini.ps1 eşitliği.

# Test planı (2026-10-15)
- Telegram şifresiz akış: telegram_kapi (hiz_asildi, acil_kilitle, oturumu_tazele, kilit-ac), mesaj_isle (kimlik -> 0 token -> kilit -> /kilitle -> hız -> tazele -> isle),
  kilitliyken claude çağrılmaz, sef_izinleri + bolmeler.json, şef modu yönlendirmesi, GUNDEM_ATFI, gonderi_baglantilari.

# Test planı (2026-10-15 zırh galerisi)
- ofis.galeri_oku (biçim zorlama), Kopru.zirhlar/zirh_ata (geçici GALERILER + atölye klasörü), sprite_hazirla.spritelari_hazirla (sentetik görsel), demir eşlemeleri. Gerçek zirhlar.json'a yazılmaz.
