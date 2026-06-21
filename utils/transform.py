import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

def convert_price(val):
    """
    Mengonversi string harga mentah (misal '$25.00') ke IDR (float64) dengan kurs 16000.
    Mengembalikan None jika harga tidak valid atau tidak tersedia.
    """
    try:
        if pd.isna(val) or not isinstance(val, str):
            return None
        val_clean = val.replace('$', '').strip()
        if val_clean.lower() == 'price unavailable' or not val_clean:
            return None
        return float(val_clean) * 16000
    except Exception as e:
        logger.debug(f"Gagal mengonversi harga '{val}': {e}")
        return None

def convert_rating(val):
    """
    Mengonversi string rating (misal 'Rating: ⭐ 4.8 / 5') menjadi nilai float.
    Mengembalikan None jika rating tidak valid, tidak diberi rating, atau kosong.
    """
    try:
        if pd.isna(val) or not isinstance(val, str):
            return None
        val_clean = val.replace('Rating:', '').replace('⭐', '').replace('/ 5', '').strip()
        if 'invalid' in val_clean.lower() or 'not rated' in val_clean.lower() or not val_clean:
            return None
        return float(val_clean)
    except Exception as e:
        logger.debug(f"Gagal mengonversi rating '{val}': {e}")
        return None

def convert_colors(val):
    """
    Mengonversi string informasi warna (misal '3 Colors') menjadi nilai integer.
    Mengembalikan None jika gagal.
    """
    try:
        if pd.isna(val) or not isinstance(val, str):
            return None
        val_clean = val.replace('Colors', '').replace('Color', '').strip()
        return int(val_clean)
    except Exception as e:
        logger.debug(f"Gagal mengonversi jumlah warna '{val}': {e}")
        return None

def convert_size(val):
    """
    Menghapus label prefix pada teks ukuran (misal 'Size: XL' menjadi 'XL').
    """
    try:
        if pd.isna(val) or not isinstance(val, str):
            return None
        return val.replace('Size:', '').strip()
    except Exception as e:
        logger.debug(f"Gagal memotong teks ukuran '{val}': {e}")
        return None

def convert_gender(val):
    """
    Menghapus label prefix pada teks gender (misal 'Gender: Men' menjadi 'Men').
    """
    try:
        if pd.isna(val) or not isinstance(val, str):
            return None
        return val.replace('Gender:', '').strip()
    except Exception as e:
        logger.debug(f"Gagal memotong teks gender '{val}': {e}")
        return None

def transform_data(df):
    """
    Fungsi transformasi utama. Melakukan pembersihan data, penyaringan baris,
    dan perubahan tipe data kolom.
    """
    logger.info("Memulai transformasi data...")
    try:
        # Melakukan duplikasi agar tidak memodifikasi DataFrame asli secara langsung
        df_clean = df.copy()
        
        # 1. Cek jika data input kosong
        if df_clean.empty:
            logger.warning("DataFrame kosong diterima untuk proses transformasi.")
            return df_clean
            
        # 2. Terapkan konversi pada masing-masing kolom
        df_clean['Price'] = df_clean['Price'].apply(convert_price)
        df_clean['Rating'] = df_clean['Rating'].apply(convert_rating)
        df_clean['Colors'] = df_clean['Colors'].apply(convert_colors)
        df_clean['Size'] = df_clean['Size'].apply(convert_size)
        df_clean['Gender'] = df_clean['Gender'].apply(convert_gender)
        
        # 3. Pembersihan data tidak valid:
        # - Hapus produk dengan nama 'Unknown Product'
        df_clean = df_clean[df_clean['Title'] != 'Unknown Product']
        
        # - Hapus baris dengan nilai kosong/null di kolom kunci
        df_clean = df_clean.dropna(subset=['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender', 'timestamp'])
        
        # - Hapus baris dengan string kosong
        for col in ['Title', 'Size', 'Gender']:
            df_clean = df_clean[df_clean[col].astype(str).str.strip() != '']
            
        # 4. Hapus data duplikat
        df_clean = df_clean.drop_duplicates()
        
        # 5. Penyesuaian tipe data akhir
        df_clean['Title'] = df_clean['Title'].astype(str)
        df_clean['Price'] = df_clean['Price'].astype('float64')
        df_clean['Rating'] = df_clean['Rating'].astype('float64')
        df_clean['Colors'] = df_clean['Colors'].astype('int64')
        df_clean['Size'] = df_clean['Size'].astype(str)
        df_clean['Gender'] = df_clean['Gender'].astype(str)
        df_clean['timestamp'] = pd.to_datetime(df_clean['timestamp'])
        
        logger.info(f"Transformasi selesai. Sisa data: {len(df_clean)} baris")
        return df_clean
        
    except Exception as e:
        logger.error(f"Error pada proses transformasi data: {e}")
        raise e
