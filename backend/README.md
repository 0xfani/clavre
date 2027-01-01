> **Update 1 Januari 2027** — Lihat [Box privat](BOX-PRIVATE.md) untuk integrasi aktif. Bagian berikut mendokumentasikan mode awal S0.

# Clavre MCP · S0 lokal

Server Python untuk satu pemilik. Contoh bawaan memakai hasil historis XLNet dan RoBERTa di MNLI-m. Status demo tersimpan di memori sampai proses berhenti. Mode standar bekerja lokal tanpa pengambilan PDF, panggilan model, penjadwalan, penulisan catatan atau akses Box. Tes khusus Fortytwo dan Box dijalankan terpisah.

## Uji di komputer Hermes Desktop

Dari folder ini, jalankan perintah berikut di PowerShell 7.

```powershell
pwsh -File .\Test-Clavre.ps1
```

Skrip memakai Python dari instalasi aktif Hermes Desktop Windows. Di komputer pengembangan, Hermes 0.21.4 memakai MCP SDK 2.3.0. Skrip berhenti jika ada beberapa manifest instalasi sehingga runtime perlu dipilih manual. Tidak ada instalasi paket atau perubahan profil permanen.

1. Tes memeriksa stdio, data sumber, batas input, izin, alur demo dan penghentian. Tes Box dan Fortytwo memakai simulasi lokal, termasuk untuk kondisi gagal.
2. `check_hermes.py` menjalankan server di port sementara pada 127.0.0.1 dan membuat profil Hermes sementara. Permintaan tanpa token atau dengan token keliru harus menghasilkan HTTP 401.
3. Handler resmi `hermes_cli.mcp_config.cmd_mcp_test` menguji koneksi dan daftar tool. Pemanggilan langsung menghindari pembaruan paket saat launcher mendeteksi profil baru. Klien MCP Hermes kemudian memanggil keenam tool lewat Streamable HTTP. Tidak ada percakapan dengan model.
4. Sesi tanpa operator harus menolak konfirmasi. Klien SDK dalam tes terpisah menyimulasikan penolakan serta persetujuan. Gunakan mode interaktif di bawah untuk menguji keputusan manusia.
5. Skrip menghentikan server dan menghapus profil sementara. Token acak hanya berlaku untuk tes itu. Keberhasilan ditandai `PASS`.

Bila memilih runtime sendiri, gunakan Python aktif yang dapat mengimpor `hermes_cli`, `tools.mcp` dan dependensi di `requirements.txt`. Jalankan `python -m unittest discover -s tests -v` lalu `python check_hermes.py`. Tes integrasi menggunakan modul internal Hermes 0.21.4 sehingga perlu diperiksa kembali saat Hermes diperbarui.

## Menguji konfirmasi di terminal Hermes

Dari folder ini jalankan perintah berikut di terminal PowerShell 7 yang bisa menerima input langsung.

```powershell
pwsh -File .\Test-Clavre.ps1 -Interactive
```

Mode ini memakai klien MCP dan prompt persetujuan bawaan Hermes. Lihat nama `demo-xlnet.md` pada pertanyaan. Ketik `o` dan Enter untuk menyetujui sekali atau `d` dan Enter untuk menolak. Prompt kedaluwarsa setelah 10 menit. Tolak atau biarkan kedaluwarsa jika tidak ingin memulai pemantauan.

Jika disetujui, skrip memeriksa bahwa Hermes mencatat tepat satu persetujuan. Skrip lalu menjalankan satu replay, membaca satu temuan, memeriksa status dan menghentikan pemantauan. Persetujuan ini hanya mengaktifkan demo selama tes. Tidak ada penyimpanan ke Box. Pada jalur penolakan, skrip memastikan tidak ada pemantauan aktif.

Untuk mencatat tahapan, tambahkan `-ReportPath .\hasil-interaksi.txt`. Gunakan nama baru setiap kali. Log mencatat waktu UTC dan hasil tahap tanpa token, isi input pengguna atau ID sesi. Periksa baris konfirmasi dan temuan untuk membedakan persetujuan dari penolakan. Baris terakhir melaporkan penutupan sesi. Mode ini tidak memerlukan percakapan model atau konfigurasi permanen di Hermes Desktop.

## Percakapan langsung Hermes Agent

Situs [Clavre](https://clavre.xyz/) dan [dokumentasi](https://clavre.xyz/docs/) berisi demo historis statis. Jalur privat untuk pengguna yang sudah masuk Fly bekerja melalui proses MCP stdio di Sprite clavre-agent. Lihat [catatan deployment](../README.md#private-pilot).

Di PowerShell 7 dari folder backend, pakai nama laporan baru. Perintah pertama memakai simulasi lokal. Perintah kedua menggunakan kredit Fortytwo dan kuota Fly.

~~~powershell
pwsh -File .\Test-Clavre.ps1 -Conversation -ReportPath .\uji-lokal.txt
pwsh -File .\Test-Clavre.ps1 -Conversation -LiveChat -Sprite -PromptKey -ReportPath .\uji-live.txt
~~~

Opsi -LiveChat memakai Laser Blue sungguhan. Opsi -Sprite memilih backend Fly, tanpa opsi ini server MCP dijalankan di komputer. Kombinasi keduanya menguji seluruh jalur. Opsi -PromptKey membuka jendela kunci tersamar. Jika sudah ada FORTYTWO_API_KEY di lingkungan proses, -PromptKey boleh dihilangkan.

Skrip chat_hermes.py membuka profil sementara, membatasi Hermes ke satu alat dan menjalankan AIAgent.run_conversation dengan pertanyaan Bahasa Indonesia tentang demo-xlnet.md. Adaptor Chat Completions di loopback menyaring konteks desktop. Permintaan pertama mengizinkan Laser Blue memilih alat. Hermes memanggilnya dan menerima hasilnya. Adaptor memvalidasi bukti terhadap salinan lokal sebelum mengirim bagian publik ke permintaan kedua untuk jawaban. Batas keluaran 128 dan 320 token. Klien Fly menangani autentikasi terpisah dari kunci model.

Laporan mencatat pertanyaan dan jawaban demo sintetis beserta pemakaian token. Kelulusan uji mengonfirmasi alur percakapan dan keberadaan angka yang diharapkan. Tetap tinjau interpretasi model. Pemeriksaan versi oleh Clavre ditampilkan terpisah. Tidak ada penyuntingan catatan atau pengaturan permanen Hermes.

## Uji klaim terstruktur melalui Hermes

Jalankan simulasi tanpa jaringan eksternal dari folder backend. Gunakan nama laporan baru pada setiap pengujian.

~~~powershell
pwsh -File .\Test-Clavre.ps1 -LaserBlue -ReportPath .\hermes-simulasi.txt
~~~

Klien MCP Hermes memanggil **clavre_verify** dengan argumen berikut.

~~~json
{"example":"xlnet-mnli-m","note_id":"demo-xlnet.md"}
~~~

Clavre membaca salinan lokal dengan ukuran dan SHA-256 yang dipatok saat uji Box. Klaim dan kedua baris skor harus sesuai dengan acuan sebelum pemanggilan model. Skor XLNet v2 berasal dari bukti historis di replay.py. Margin memakai poin persentase dan dihitung lokal dengan Decimal. Hasil perbandingan lokal tersedia di **local_verdict**. Kondisi pelatihan berbeda, sehingga statusnya **context_changed**.

| Mode di clavre_status | Perilaku |
|---|---|
| off | Server biasa. Analisis lokal tetap bisa dijalankan. Kolom fortytwo bernilai null meskipun kunci tersedia. |
| simulated | Opsi -LaserBlue menguji format permintaan dan validasi jawaban dengan httpx.MockTransport. Tidak ada inferensi. |
| live_once | Opsi -LaserBlueLiveOnce mengizinkan satu permintaan yang memotong kredit. Periksa izin dan saldo lebih dulu. |

### Uji live dengan persetujuan pemilik

~~~powershell
pwsh -File .\Test-Clavre.ps1 -LaserBlueLiveOnce -PromptKey -ReportPath .\hermes-live.txt
~~~

Masukkan kunci di jendela lokal tersamar dan pilih **Jalankan sekali**. Menutup jendela atau memilih **Batal** menghentikan tes sebelum pengiriman. Jika variabel proses FORTYTWO_API_KEY sudah disiapkan, hilangkan -PromptKey. Hindari menaruh kunci di argumen perintah, repositori, profil Hermes, laporan atau chat.

Klien Hermes terhubung ke Clavre di 127.0.0.1. Hanya proses tes Clavre yang menghubungi [Chat Completions Fortytwo](https://docs.fortytwo.network/docs/chat-completions) melalui HTTPS. Data contoh yang dikirim terdiri dari satu kalimat klaim dan tiga skor dengan label model dan versi. Permintaan juga berisi instruksi perbandingan dan skema JSON. Adaptor memakai fortytwo/laser-blue, keluaran maksimal 128 token, penalaran tambahan nonaktif, tanpa alat eksternal, pengalihan HTTP atau percobaan ulang. [Tarif dan risiko biaya saat terjadi kegagalan](https://docs.fortytwo.network/docs/pricing) berlaku. [Ketentuan kredit grant](https://docs.fortytwo.network/docs/promotional-credits) dapat mencakup pengumpulan masukan dan keluaran.

Hasil model hanya diterima jika identitas model, penghentian normal, struktur data dan kesimpulan cocok dengan hitungan lokal. Kegagalan menghentikan tes. Periksa pemakaian di Fortytwo sebelum memulai proses baru. Laporan hanya memuat tahapan, hasil terstruktur terpilih dan jumlah token saat live. Untuk mengganti kunci pada pengujian berikutnya, masukkan kunci baru ketika diminta.

Uji ini memakai klien MCP Hermes dan endpoint Fortytwo langsung dari backend lokal. Percakapan bebas Hermes, gateway Fortytwo di Sprite, pemeriksaan PDF baru dan penjadwalan belum tercakup.

## Uji Box terpisah

Lihat [langkah instalasi dan pengujian](BOX-PRIVATE.md). Mode khusus `-BoxFileId` membangunkan Sprite untuk satu pembacaan dari Hermes. Server MCP dan tes regresi biasa tidak mengaktifkan Sprite.

## Menjalankan server lokal

Dengan Python yang memiliki dependensi tersebut, gunakan `python -m clavre_mcp` untuk stdio. Klien perlu menjalankan proses dari folder ini. Untuk Streamable HTTP lokal, siapkan variabel proses `CLAVRE_LOCAL_TOKEN` dengan token acak minimal 32 karakter. Gunakan token yang sama di header Authorization skema Bearer. Jangan menyimpan token di source atau log. Jalankan `python -m clavre_mcp --http`. Endpoint lokal adalah `http://127.0.0.1:4318/mcp`. Hentikan dengan Ctrl+C. Mode lokal belum menyediakan OAuth atau layanan publik.

## Kontrak demo

| Tool | Cara menguji |
|---|---|
| `clavre_status` | Panggil tanpa argumen. Periksa `mode`, dukungan formulir, status pemantauan dan batas integrasi. |
| `clavre_verify` | Gunakan `{"example":"xlnet-mnli-m"}`. Tambahkan note_id untuk analisis salinan lokal atau watch_id aktif untuk merekam temuan sementara. Keduanya tidak dapat digabung. |
| `clavre_watch` | Mulai dengan `{"phase":"prepare"}` untuk catatan bawaan `demo-xlnet.md`. Teruskan `proposal_id` pada fase `confirm`. Pemilik harus menyetujui lewat formulir MCP. |
| `clavre_changes` | Masukkan `watch_id` untuk melihat bukti, ID temuan dan revisi. Membaca temuan tidak mengubah keputusan. |
| `clavre_approve` | Uji `keep_original` dengan `finding_id`, `revision` dan `request_id`. Ulangi ID yang sama untuk keputusan yang sama. `save_companion` selalu diblokir. |
| `clavre_unwatch` | Gunakan `watch_id` aktif dan `confirm` bernilai true untuk menghapus status sementara. |

Angka masukan dikurasi dari [XLNet v1 tabel 4](https://arxiv.org/pdf/1906.08237v1#page=10), [XLNet v2 tabel 5](https://arxiv.org/pdf/1906.08237v2#page=8) dan [RoBERTa v1 tabel 5](https://arxiv.org/pdf/1907.11692v1#page=8). Server menghitung selisih poin persentase dengan Decimal dan menandai perubahan kondisi pelatihan. Replay tidak membuktikan pemeriksaan terjadwal.
