import cv2
import numpy as np
from pyzbar.pyzbar import decode
import pandas as pd
import time
from datetime import datetime
import os


FILE_DATABASE = 'database_gudang.xlsx'
FILE_LOG = 'laporan_scan_harian.csv'


data_gudang = None

def muat_database():
    """Membaca Excel Master Data"""
    global data_gudang
    try:
    
        data_gudang = pd.read_excel(FILE_DATABASE, sheet_name='MasterData', dtype={'ID_Barang': str})
        
        data_gudang['ID_Barang'] = data_gudang['ID_Barang'].str.strip()
        print(f"[INFO] Database dimuat: {len(data_gudang)} item terdaftar.")
    except Exception as e:
        print(f"[ERROR] Gagal baca Excel: {e}")
        print("Pastikan file 'database_gudang.xlsx' sudah dibuat!")

def simpan_log(id_barang, nama_barang, status):
    """Menyimpan log scan ke file CSV"""
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    file_exists = os.path.isfile(FILE_LOG)
    
    try:
        with open(FILE_LOG, 'a') as f:
            
            if not file_exists:
                f.write("Waktu,ID_Barang,Nama_Barang,Status_Scan\n")
            
            f.write(f"{waktu},{id_barang},{nama_barang},{status}\n")
        print(f"[LOG] Data {id_barang} tersimpan.")
    except Exception as e:
        print(f"[LOG ERROR] Gagal simpan: {e}")


print("--- SISTEM KLASIFIKASI GUDANG ---")
print("Sedang menyiapkan kamera...")


muat_database()


cap = cv2.VideoCapture(0) 
cap.set(3, 1280) # Lebar layar kamera
cap.set(4, 720)  # Tinggi layar kamera

last_scan_data = ""
last_scan_time = 0
pesan_layar = "SIAP SCAN..."
warna_box = (255, 0, 0) # Biru (Standby)

while True:
    success, img = cap.read()
    
    
    if not success:
        print("Gagal membaca kamera! Coba restart program.")
        break

    current_time = time.time()

    # --- PROSES DETEKSI QR ---
    decoded_objects = decode(img)
    
    for barcode in decoded_objects:
        qr_code = barcode.data.decode('utf-8').strip()
        
        # Logika: Jangan scan kode yang sama terus-menerus dalam 3 detik
        if qr_code != last_scan_data or (current_time - last_scan_time > 3.0):
            last_scan_data = qr_code
            last_scan_time = current_time
            

            if data_gudang is not None:
                hasil = data_gudang[data_gudang['ID_Barang'] == qr_code]
                
                if not hasil.empty:
                    # --- JIKA BARANG DITEMUKAN ---
                    nama = hasil.iloc[0]['Nama_Barang']
                    kategori = hasil.iloc[0]['Kategori']
                    rak = hasil.iloc[0]['Lokasi_Rak']
                    
                    pesan_layar = f"{nama} -> {kategori} ({rak})"
                    warna_box = (0, 255, 0) # Hijau
                    
                    simpan_log(qr_code, nama, "SUKSES")
                else:
                    # --- JIKA TIDAK DITEMUKAN ---
                    pesan_layar = f"TIDAK DIKENAL: {qr_code}"
                    warna_box = (0, 0, 255) # Merah
                    
                    simpan_log(qr_code, "Unknown", "GAGAL")

        # Gambar Kotak di sekeliling QR Code
        pts = np.array([barcode.polygon], np.int32)
        pts = pts.reshape((-1, 1, 2))
        cv2.polylines(img, [pts], True, warna_box, 5)


    cv2.rectangle(img, (0, 0), (1280, 80), warna_box, cv2.FILLED)
    

    cv2.putText(img, pesan_layar, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 
                1.0, (255, 255, 255), 2)
    

    cv2.putText(img, "Tekan 'Q' di keyboard untuk Keluar", (20, 650), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)


    cv2.imshow('Sistem Klasifikasi Gudang', img)
    
    # Tombol Keluar (Tekan Q)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Bersihkan sisa memori kamera saat tutup
cap.release()
cv2.destroyAllWindows()