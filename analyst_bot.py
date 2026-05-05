import tkinter as tk
from tkinter import messagebox
import mss
import mss.tools
from PIL import Image
import google.generativeai as genai
import json
import datetime
import threading
import os
import sys
import keyboard

# ==========================================
# PENGATURAN API KEY GEMINI
# ==========================================
# Ganti dengan API Key milik Anda!
API_KEY = "MASUKKAN_API_KEY_GEMINI_ANDA_DISINI" 
genai.configure(api_key=API_KEY)

# Gunakan model Gemini 2.5 Flash (Model standar tercepat yang tersedia saat ini)
model = genai.GenerativeModel('gemini-2.5-flash')

class AnalystApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Analyst Bot")
        self.root.geometry("200x60")
        self.root.attributes("-topmost", True)
        self.root.resizable(False, False)
        
        # Frame untuk menampung dua tombol
        btn_frame = tk.Frame(root)
        btn_frame.pack(expand=True, fill=tk.BOTH)
        
        # Tombol Analyst
        self.analyze_btn = tk.Button(btn_frame, text="Analyst", font=("Helvetica", 14, "bold"), bg="#00ffcc", fg="black", command=self.start_analysis)
        self.analyze_btn.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        
        # Tombol Exit (Emergency Exit)
        self.exit_btn = tk.Button(btn_frame, text="X", font=("Helvetica", 14, "bold"), bg="#ff3333", fg="white", width=2, command=self.emergency_exit)
        self.exit_btn.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.overlays = []
        
        # Mendaftarkan Global Hotkey F12 untuk Emergency Exit
        try:
            keyboard.add_hotkey('f12', self.emergency_exit)
        except Exception as e:
            print("Peringatan: Gagal mendaftarkan hotkey global F12:", e)

    def emergency_exit(self):
        """Tutup paksa program (Emergency Exit)"""
        print("Emergency Exit Ditekan! Menutup program...")
        try:
            self.root.quit()
            sys.exit(0)
        except:
            os._exit(0)

    def start_analysis(self):
        if len(API_KEY) < 20:
            messagebox.showwarning("API Key", "Silakan masukkan API Key Gemini Anda di dalam kode (analyst_bot.py) terlebih dahulu!")
            return
            
        self.clear_overlays()
        self.analyze_btn.config(text="Analyzing...", bg="#ffff00", state=tk.DISABLED)
        self.root.update()
        
        # Sembunyikan window sementara agar tidak ikut tertangkap layar saat screenshot
        self.root.withdraw()
        self.root.after(300, self.take_screenshot_and_analyze)

    def take_screenshot_and_analyze(self):
        try:
            with mss.mss() as sct:
                # Mengambil monitor utama
                monitor = sct.monitors[1]
                sct_img = sct.grab(monitor)
                img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                
                # Simpan img size ke dalam atribut untuk kalkulasi koordinat nanti
                self.current_img_w = monitor["width"]
                self.current_img_h = monitor["height"]
                self.monitor_left = monitor["left"]
                self.monitor_top = monitor["top"]
                
            self.root.deiconify() # Tampilkan tombol Analyst kembali
            
            # Jalankan analisis di background thread agar aplikasi tidak nge-freeze
            threading.Thread(target=self.analyze_image, args=(img,)).start()
        except Exception as e:
            self.root.deiconify()
            self.show_error(f"Gagal Screenshot: {e}")

    def analyze_image(self, img):
        try:
            prompt = """
            Kamu adalah AI Asisten Ujian tingkat lanjut (Pakar Akademik).
            Tugasmu:
            1. Pindai SELURUH gambar dan temukan SEMUA pertanyaan/soal beserta pilihan jawabannya yang terlihat di layar.
            2. Untuk setiap soal, lakukan analisis mendalam step-by-step berdasarkan ilmu pengetahuan yang valid untuk mencari jawaban yang 100% benar.
            3. Temukan posisi koordinat bounding box (kotak batas) dari huruf pilihan jawaban yang benar (misal huruf A, B, C, D) di gambar.
            4. Koordinat dalam format [ymin, xmin, ymax, xmax] dengan skala relatif 0 hingga 1000 (0 adalah paling atas/kiri, 1000 adalah paling bawah/kanan layar). 
            5. Kembalikan respons HANYA dalam format Array JSON murni (List of JSON objects).
            
            Format JSON Wajib (Array):
            [
                {
                    "soal": "teks pertanyaan 1...",
                    "jawaban_benar": "teks lengkap jawaban yang benar",
                    "analisis": "Penjelasan mendalam step-by-step mengapa jawaban ini benar berdasarkan fakta",
                    "box_2d": [ymin, xmin, ymax, xmax]
                },
                {
                    "soal": "teks pertanyaan 2...",
                    "jawaban_benar": "teks lengkap jawaban yang benar",
                    "analisis": "Penjelasan mendalam step-by-step mengapa jawaban ini benar berdasarkan fakta",
                    "box_2d": [ymin, xmin, ymax, xmax]
                }
            ]
            """
            
            response = model.generate_content([prompt, img])
            text_response = response.text.strip()
            
            # Bersihkan markdown formatting JSON jika terbawa oleh respon Gemini
            if text_response.startswith("```json"):
                text_response = text_response.split("```json")[1].split("```")[0].strip()
            elif text_response.startswith("```"):
                text_response = text_response.split("```")[1].split("```")[0].strip()
                
            data_list = json.loads(text_response)
            
            # Jika AI mengembalikan objek tunggal (bukan list), ubah menjadi list
            if isinstance(data_list, dict):
                data_list = [data_list]
            
            for data in data_list:
                # Simpan log/riwayat ke file teks
                self.save_log(data)
                
                # Gambar tanda (Checkmark/Coretan) di layar menggunakan koordinat
                box = data.get("box_2d", [0, 0, 0, 0])
                self.root.after(0, self.draw_mark, box, data.get("jawaban_benar", ""))
            
            self.root.after(0, lambda: self.analyze_btn.config(text="Analyst", bg="#00ffcc", state=tk.NORMAL))
            
        except Exception as e:
            self.root.after(0, self.show_error, str(e))

    def save_log(self, data):
        try:
            log_teks = f"=== {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n"
            log_teks += f"Soal     : {data.get('soal', '')}\n"
            log_teks += f"Jawaban  : {data.get('jawaban_benar', '')}\n"
            log_teks += f"Analisis : {data.get('analisis', '')}\n\n"
            
            # Simpan di file riwayat_analisis.txt di folder tempat skrip ini berjalan
            with open("riwayat_analisis.txt", "a", encoding="utf-8") as f:
                f.write(log_teks)
        except Exception as e:
            print("Gagal menyimpan log:", e)

    def draw_mark(self, box, jawaban_teks):
        ymin, xmin, ymax, xmax = box
        
        # Jika AI gagal memberikan koordinat yang valid (mengembalikan 0), 
        # tampilkan jawaban secara mengambang di tengah layar
        if ymin == 0 and xmin == 0 and ymax == 0 and xmax == 0:
            self.show_floating_answer(jawaban_teks)
            return
            
        # Perbaikan Skala Akurasi Koordinat: 
        # Gunakan resolusi 'logical' dari tkinter, bukan resolusi 'physical' dari screenshot.
        # Ini penting agar penanda tidak meleset saat layar Windows menggunakan scaling (misal 125% atau 150%).
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        
        y1 = int(ymin * sh / 1000)
        x1 = int(xmin * sw / 1000)
        y2 = int(ymax * sh / 1000)
        x2 = int(xmax * sw / 1000)
        
        overlay = tk.Toplevel(self.root)
        overlay.attributes("-topmost", True)
        overlay.attributes("-transparentcolor", "black") # Warna hitam akan menjadi tembus pandang
        overlay.overrideredirect(True)
        
        # Buat ukuran kotak overlay yang mencakup area teks
        w = max(50, x2 - x1 + 80)
        h = max(50, y2 - y1 + 50)
        
        # Posisikan sedikit di sebelah kiri teks (misal pas di huruf A/B/C)
        pos_x = x1 - 30
        pos_y = y1 - 15
        
        overlay.geometry(f"{w}x{h}+{pos_x}+{pos_y}")
        
        canvas = tk.Canvas(overlay, width=w, height=h, bg="black", highlightthickness=0)
        canvas.pack()
        
        # 1. Menandai huruf awal (misal A) dengan coretan (Strikethrough) warna merah
        canvas.create_line(30, h//2, w-10, h//2, fill="red", width=4)
        
        # 2. Menandai di samping jawaban dengan Centang hijau
        canvas.create_text(20, h//2, text="✔", fill="#00ff00", font=("Arial", 28, "bold"))
        
        self.overlays.append(overlay)
        
        # Hapus overlay otomatis setelah 10 detik agar tidak menutupi layar selamanya
        overlay.after(10000, overlay.destroy)

    def show_floating_answer(self, text):
        """Tampilkan jawaban mengambang jika koordinat spesifik gagal ditemukan."""
        overlay = tk.Toplevel(self.root)
        overlay.attributes("-topmost", True)
        overlay.overrideredirect(True)
        
        w, h = 500, 150
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        
        # Geser jendela jika ada lebih dari 1 agar tidak tumpang tindih
        offset_y = len(self.overlays) * 160
        overlay.geometry(f"{w}x{h}+{sw//2 - w//2}+{sh//2 - h//2 + offset_y}")
        
        frame = tk.Frame(overlay, bg="#222", bd=5, relief=tk.RAISED)
        frame.pack(fill=tk.BOTH, expand=True)
        
        lbl_title = tk.Label(frame, text="✔ Jawaban Ditemukan:", fg="#00ffcc", bg="#222", font=("Arial", 14, "bold"))
        lbl_title.pack(pady=10)
        
        lbl_ans = tk.Label(frame, text=text, fg="white", bg="#222", font=("Arial", 16), wraplength=450)
        lbl_ans.pack()
        
        self.overlays.append(overlay)
        overlay.after(10000, overlay.destroy)

    def clear_overlays(self):
        for ov in self.overlays:
            if ov.winfo_exists():
                ov.destroy()
        self.overlays.clear()

    def show_error(self, err):
        self.analyze_btn.config(text="Analyst", bg="#00ffcc", state=tk.NORMAL)
        messagebox.showerror("Error", f"Terjadi kesalahan:\n{err}")

if __name__ == "__main__":
    root = tk.Tk()
    app = AnalystApp(root)
    root.mainloop()
