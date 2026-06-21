import pytest
import pandas as pd
import numpy as np
from utils.transform import (
    convert_price,
    convert_rating,
    convert_colors,
    convert_size,
    convert_gender,
    transform_data
)

class FaultyString(str):
    """
    Subclass str yang dibuat khusus untuk memicu TypeError pada replace
    guna menguji error handling di unit test.
    """
    def replace(self, *args, **kwargs):
        raise TypeError("Error replace disimulasikan")

def test_convert_price():
    """
    Menguji konversi format harga mentah dari USD ke Rupiah.
    """
    assert convert_price("$25.00") == 400000.0
    assert convert_price("$102.15") == 102.15 * 16000
    assert convert_price("Price Unavailable") is None
    assert convert_price("bukan_angka") is None
    assert convert_price(None) is None
    assert convert_price(np.nan) is None

def test_convert_rating():
    """
    Menguji pembersihan string rating menjadi tipe float.
    """
    assert convert_rating("Rating: ⭐ 4.8 / 5") == 4.8
    assert convert_rating("Rating: ⭐ 3.9 / 5") == 3.9
    assert convert_rating("Rating: ⭐ Invalid Rating / 5") is None
    assert convert_rating("Rating: Not Rated") is None
    assert convert_rating("bukan_rating") is None
    assert convert_rating(None) is None

def test_convert_colors():
    """
    Menguji pembersihan string informasi warna menjadi integer.
    """
    assert convert_colors("3 Colors") == 3
    assert convert_colors("5 Colors") == 5
    assert convert_colors("bukan_integer") is None
    assert convert_colors(None) is None

def test_convert_size():
    """
    Menguji pemotongan teks label ukuran menjadi string bersih.
    """
    assert convert_size("Size: XL") == "XL"
    assert convert_size("Size: M") == "M"
    assert convert_size(None) is None
    assert convert_size(FaultyString("Size: XL")) is None

def test_convert_gender():
    """
    Menguji pemotongan teks label gender menjadi string bersih.
    """
    assert convert_gender("Gender: Men") == "Men"
    assert convert_gender("Gender: Unisex") == "Unisex"
    assert convert_gender(None) is None
    assert convert_gender(FaultyString("Gender: Men")) is None

def test_transform_data_pipeline():
    """
    Menguji alur transformasi lengkap: menghapus Unknown Product, duplikat,
    baris kosong/tidak lengkap, dan tipe data akhir.
    """
    raw_data = {
        'Title': ['T-shirt 2', 'Unknown Product', 'Hoodie 3', 'T-shirt 2', 'Pants 4'],
        'Price': ['$102.15', '$100.00', '$496.88', '$102.15', 'Price Unavailable'],
        'Rating': ['Rating: ⭐ 3.9 / 5', 'Rating: ⭐ Invalid Rating / 5', 'Rating: ⭐ 4.8 / 5', 'Rating: ⭐ 3.9 / 5', 'Rating: ⭐ 3.3 / 5'],
        'Colors': ['3 Colors', '5 Colors', '3 Colors', '3 Colors', '3 Colors'],
        'Size': ['Size: M', 'Size: M', 'Size: L', 'Size: M', 'Size: XL'],
        'Gender': ['Gender: Women', 'Gender: Men', 'Gender: Unisex', 'Gender: Women', 'Gender: Men'],
        'timestamp': ['2026-06-14T23:00:00'] * 5
    }
    df = pd.DataFrame(raw_data)
    
    transformed_df = transform_data(df)
    
    # Hasil akhir yang diharapkan:
    # 1. 'Unknown Product' dihapus.
    # 2. Duplikat 'T-shirt 2' dibersihkan.
    # 3. 'Pants 4' dengan harga Price Unavailable dieliminasi.
    assert len(transformed_df) == 2
    assert set(transformed_df['Title'].tolist()) == {'T-shirt 2', 'Hoodie 3'}
    
    # Pastikan tipe data kolom tepat
    assert transformed_df['Price'].dtype == 'float64'
    assert transformed_df['Rating'].dtype == 'float64'
    assert transformed_df['Colors'].dtype == 'int64'
    assert transformed_df['Title'].dtype in ['object', 'O']
    assert transformed_df['Size'].dtype in ['object', 'O']
    assert transformed_df['Gender'].dtype in ['object', 'O']
    assert pd.api.types.is_datetime64_any_dtype(transformed_df['timestamp'])

def test_transform_data_empty():
    """
    Menguji perilaku fungsi jika diinput DataFrame kosong.
    """
    df = pd.DataFrame()
    transformed_df = transform_data(df)
    assert transformed_df.empty

def test_transform_data_exception():
    """
    Menguji fungsi transform_data menghasilkan Exception ketika diinput parameter tidak valid.
    """
    with pytest.raises(Exception):
        transform_data(None)
