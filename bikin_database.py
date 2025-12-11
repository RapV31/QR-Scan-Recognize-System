import pandas as pd
import xlsxwriter

# 1. Data Barang
data_master = {
    'ID_Barang': ['BRG-001', 'BRG-002', 'BRG-003', 'BRG-004', 'BRG-005'],
    'Nama_Barang': ['Laptop Asus', 'Kecap Bango', 'Palu Thor', 'Monitor LG', 'Sabun Lifebuoy'],
    'Kategori': ['Elektronik', 'FMCG - Makanan', 'Perkakas', 'Elektronik', 'FMCG - Kebersihan'],
    'Lokasi_Rak': ['Rak A-1', 'Rak B-3', 'Rak C-9', 'Rak A-2', 'Rak B-1']
}

# 2. Buat DataFrame (Perhatikan: pd.DataFrame, bukan pd.read_DataFrame)
df = pd.DataFrame(data_master)

# 3. Simpan ke Excel
try:
    writer = pd.ExcelWriter('database_gudang.xlsx', engine='xlsxwriter')
    df.to_excel(writer, sheet_name='MasterData', index=False)
    writer.close()
    print("SUKSES! File 'database_gudang.xlsx' berhasil dibuat.")
except Exception as e:
    print(f"Gagal membuat file: {e}")