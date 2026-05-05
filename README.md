# Analyst Bot (AI Assistant for Quizzes & Forms)

Aplikasi bot cerdas berbasis Python yang dapat membaca layar laptop Anda (seperti saat membuka soal atau Google Form), menganalisis pertanyaan tersebut menggunakan Google Gemini AI, dan secara otomatis menunjukkan jawaban yang 100% benar langsung di layar Anda!

Aplikasi ini akan mencoret huruf opsi (misalnya A/B/C) dengan garis merah dan memberikan tanda centang hijau di samping jawaban yang benar, serta menyimpan seluruh log riwayat soal ke dalam file.

## 🌟 Fitur Utama
- **Screenshot Cepat & Pintar:** Menggunakan `mss` untuk menangkap soal dari layar.
- **Tanda Visual Langsung di Layar:** Bot akan menggambar overlay transparan di atas layar, mencoret opsi yang benar dengan warna merah, dan memberikan centang hijau secara tepat.
- **Ditenagai Gemini 1.5 Pro:** AI yang sangat pintar, mampu membaca gambar (OCR internal) dan memproses koordinat di layar sekaligus mencari jawaban terakurat.
- **Catat Riwayat Otomatis:** Setiap soal dan jawaban akan disimpan beserta alasannya di `riwayat_analisis.txt`.

## 🛠️ Persyaratan
- Python 3.8 atau lebih baru.
- Koneksi Internet yang stabil.
- API Key Google Gemini (Gratis, bisa didapatkan dari [Google AI Studio](https://aistudio.google.com/)).

## 📥 Cara Instalasi

1. Buka Terminal (Command Prompt / PowerShell) dan arahkan ke folder ini.
2. Install pustaka Python yang dibutuhkan dengan menjalankan perintah berikut:
   ```bash
   pip install -r requirements.txt
   ```
3. Buka file `analyst_bot.py` menggunakan teks editor (Notepad, VS Code, dll).
4. Cari baris berikut di bagian atas kode:
   ```python
   API_KEY = "MASUKKAN_API_KEY_GEMINI_ANDA_DISINI"
   ```
5. Ganti teks tersebut dengan API Key Gemini milik Anda.
6. Simpan file.

## 🚀 Cara Menggunakan
1. Jalankan aplikasi bot dengan perintah:
   ```bash
   python analyst_bot.py
   ```
2. Sebuah tombol kecil mengambang bertuliskan **"Analyst"** akan muncul di layar dan selalu berada di paling atas (always on top).
3. Buka halaman soal ujian, kuis, atau Google Form yang ingin dijawab. Pastikan soal dan opsi pilihan ganda terlihat jelas di layar utama.
4. Klik tombol **Analyst**.
5. Tombol tersebut akan menghilang sesaat untuk menangkap layar, lalu berubah tulisan menjadi "Analyzing...".
6. Tunggu beberapa detik (tergantung koneksi internet Anda). Bot akan memproses gambar ke Gemini.
7. Tanda **coretan merah dan centang hijau** (✔) akan muncul mengambang langsung di atas jawaban yang benar! (Tanda ini akan hilang otomatis setelah 10 detik).
8. Untuk melihat riwayat lengkap pertanyaan dan alasannya, buka file `riwayat_analisis.txt` di dalam folder yang sama.

## 💡 Catatan
- Bot ini membaca layar monitor Anda yang aktif. Pastikan tidak ada jendela lain yang menutupi teks soal ketika menekan tombol Analyst.
- Aplikasi ini dibuat untuk tujuan edukasi dan demonstrasi integrasi AI Vision API.
