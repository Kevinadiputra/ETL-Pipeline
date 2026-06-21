import pytest
from unittest.mock import MagicMock, patch
import requests
import pandas as pd
from utils.extract import extract_page, extract_data

# HTML dummy untuk pengujian unit test
MOCK_HTML = """
<!DOCTYPE html>
<html>
<body>
    <div class="collection-grid" id="collectionList">
        <div class="collection-card">
            <h3 class="product-title">T-shirt 2</h3>
            <div class="price-container"><span class="price">$102.15</span></div>
            <p style="font-size: 14px; color: #777;">Rating: ⭐ 3.9 / 5</p>
            <p style="font-size: 14px; color: #777;">3 Colors</p>
            <p style="font-size: 14px; color: #777;">Size: M</p>
            <p style="font-size: 14px; color: #777;">Gender: Women</p>
        </div>
        <div class="collection-card">
            <h3 class="product-title">Unknown Product</h3>
            <p class="price">Price Unavailable</p>
            <p style="font-size: 14px; color: #777;">Rating: ⭐ Invalid Rating / 5</p>
            <p style="font-size: 14px; color: #777;">5 Colors</p>
            <p style="font-size: 14px; color: #777;">Size: M</p>
            <p style="font-size: 14px; color: #777;">Gender: Men</p>
        </div>
    </body>
</html>
"""

def test_extract_page_success():
    """
    Menguji fungsi extract_page ketika request berhasil mengembalikan halaman HTML.
    """
    mock_session = MagicMock()
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.content = MOCK_HTML.encode('utf-8')
    mock_session.get.return_value = mock_response
    
    data = extract_page(page_num=1, session=mock_session)
    
    assert len(data) == 2
    assert data[0]['Title'] == "T-shirt 2"
    assert data[0]['Price'] == "$102.15"
    assert "3.9 / 5" in data[0]['Rating']
    assert data[0]['Colors'] == "3 Colors"
    assert data[0]['Size'] == "Size: M"
    assert data[0]['Gender'] == "Gender: Women"

@patch('utils.extract.requests.Session')
def test_extract_page_session_none(mock_session_class):
    """
    Menguji extract_page ketika parameter session bernilai None.
    """
    mock_session = MagicMock()
    mock_session_class.return_value = mock_session
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.content = MOCK_HTML.encode('utf-8')
    mock_session.get.return_value = mock_response
    
    data = extract_page(page_num=1, session=None)
    assert len(data) == 2
    mock_session_class.assert_called_once()

def test_extract_page_non_200():
    """
    Menguji extract_page ketika server merespon dengan status code selain 200.
    """
    mock_session = MagicMock()
    mock_response = MagicMock()
    mock_response.status_code = 404
    mock_session.get.return_value = mock_response
    
    data = extract_page(page_num=1, session=mock_session)
    assert data == []

def test_extract_page_timeout():
    """
    Menguji antisipasi penanganan error timeout pada request halaman.
    """
    mock_session = MagicMock()
    mock_session.get.side_effect = requests.exceptions.Timeout("Request timeout")
    
    with pytest.raises(requests.exceptions.Timeout):
        extract_page(page_num=1, session=mock_session)

def test_extract_page_connection_error():
    """
    Menguji penanganan error koneksi saat scraping.
    """
    mock_session = MagicMock()
    mock_session.get.side_effect = requests.exceptions.ConnectionError("Connection error")
    
    with pytest.raises(requests.exceptions.ConnectionError):
        extract_page(page_num=1, session=mock_session)

def test_extract_page_general_exception():
    """
    Menguji penanganan error umum tak terduga pada extract_page.
    """
    mock_session = MagicMock()
    mock_session.get.side_effect = Exception("General error")
    
    with pytest.raises(Exception):
        extract_page(page_num=1, session=mock_session)

def test_extract_page_parsing_exception():
    """
    Menguji ketahanan kode ketika terjadi error saat melakukan parsing elemen HTML.
    """
    mock_session = MagicMock()
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.content = MOCK_HTML.encode('utf-8')
    mock_session.get.return_value = mock_response
    
    mock_card = MagicMock()
    mock_card.find.side_effect = Exception("Parsing error")
    
    with patch('utils.extract.BeautifulSoup') as mock_bs:
        mock_soup = MagicMock()
        mock_soup.find_all.return_value = [mock_card]
        mock_bs.return_value = mock_soup
        
        data = extract_page(page_num=1, session=mock_session)
        assert data == []

@patch('utils.extract.extract_page')
def test_extract_data_loop(mock_extract_page):
    """
    Menguji iterasi penarikan data lintas beberapa halaman.
    """
    mock_extract_page.return_value = [
        {'Title': 'A', 'Price': '$10', 'Rating': '4/5', 'Colors': '1', 'Size': 'S', 'Gender': 'Men', 'timestamp': '2026'}
    ]
    
    df = extract_data(start_page=1, end_page=3)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 3
    assert mock_extract_page.call_count == 3

@patch('utils.extract.extract_page')
def test_extract_data_loop_failure(mock_extract_page):
    """
    Menguji penghentian pipeline ekstraksi jika salah satu halaman gagal total.
    """
    mock_extract_page.side_effect = ValueError("Error ekstraksi")
    
    with pytest.raises(ValueError):
        extract_data(start_page=1, end_page=2)
