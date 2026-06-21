import pytest
import os
import pandas as pd
from unittest.mock import MagicMock, patch
from utils.load import save_to_csv, save_to_google_sheets

@pytest.fixture
def sample_df():
    """
    Membuat DataFrame contoh hasil pembersihan.
    """
    data = {
        'Title': ['T-shirt 2', 'Hoodie 3'],
        'Price': [1634400.0, 7950080.0],
        'Rating': [3.9, 4.8],
        'Colors': [3, 3],
        'Size': ['M', 'L'],
        'Gender': ['Women', 'Unisex'],
        'timestamp': [pd.Timestamp('2026-06-14 23:00:00'), pd.Timestamp('2026-06-14 23:00:00')]
    }
    return pd.DataFrame(data)

def test_save_to_csv_success(sample_df, tmp_path):
    """
    Menguji keberhasilan penyimpanan file CSV lokal.
    """
    filepath = tmp_path / "test_products.csv"
    success = save_to_csv(sample_df, str(filepath))
    assert success is True
    assert os.path.exists(filepath)
    
    # Baca kembali dan konfirmasi
    df_loaded = pd.read_csv(filepath)
    assert len(df_loaded) == 2
    assert df_loaded.iloc[0]['Title'] == "T-shirt 2"

def test_save_to_csv_failure(sample_df):
    """
    Menguji penanganan error ketika lokasi penulisan CSV tidak valid.
    """
    with pytest.raises(Exception):
        save_to_csv(sample_df, "/folder_tidak_ada_xyz/file.csv")

@patch('utils.load.service_account.Credentials.from_service_account_file')
@patch('utils.load.build')
@patch('utils.load.os.path.exists')
def test_save_to_google_sheets_success(mock_exists, mock_build, mock_creds, sample_df):
    """
    Menguji proses penyimpanan ke Google Sheets dengan ID valid.
    """
    mock_exists.return_value = True
    
    # Mock respons dari API klien Google Sheets
    mock_service = MagicMock()
    mock_spreadsheets = MagicMock()
    mock_values = MagicMock()
    mock_clear = MagicMock()
    mock_update = MagicMock()
    
    mock_build.return_value = mock_service
    mock_service.spreadsheets.return_value = mock_spreadsheets
    mock_spreadsheets.values.return_value = mock_values
    mock_values.clear.return_value = mock_clear
    mock_values.update.return_value = mock_update
    
    mock_clear.execute.return_value = {}
    mock_update.execute.return_value = {'updatedCells': 14}
    
    success = save_to_google_sheets(sample_df, spreadsheet_id="mock_id")
    
    assert success is True
    mock_exists.assert_called_once_with("google-sheets-api.json")
    mock_creds.assert_called_once()
    mock_build.assert_called_once_with('sheets', 'v4', credentials=mock_creds.return_value)
    mock_values.clear.assert_called_once()
    mock_values.update.assert_called_once()

@patch('utils.load.service_account.Credentials.from_service_account_file')
@patch('utils.load.build')
@patch('utils.load.os.path.exists')
def test_save_to_google_sheets_from_env(mock_exists, mock_build, mock_creds, sample_df):
    """
    Menguji pembacaan ID Spreadsheet dari environment variable jika argumen fungsi kosong.
    """
    mock_exists.return_value = True
    
    mock_service = MagicMock()
    mock_spreadsheets = MagicMock()
    mock_values = MagicMock()
    mock_clear = MagicMock()
    mock_update = MagicMock()
    
    mock_build.return_value = mock_service
    mock_service.spreadsheets.return_value = mock_spreadsheets
    mock_spreadsheets.values.return_value = mock_values
    mock_values.clear.return_value = mock_clear
    mock_values.update.return_value = mock_update
    
    mock_clear.execute.return_value = {}
    mock_update.execute.return_value = {'updatedCells': 14}
    
    with patch.dict(os.environ, {"GOOGLE_SPREADSHEET_ID": "env_sheet_id"}):
        success = save_to_google_sheets(sample_df, spreadsheet_id=None)
        assert success is True

def test_save_to_google_sheets_missing_id(sample_df):
    """
    Menguji penolakan proses upload jika ID Spreadsheet tidak ditemukan di parameter maupun env.
    """
    with patch.dict(os.environ, {}, clear=True):
        success = save_to_google_sheets(sample_df, spreadsheet_id=None)
        assert success is False

def test_save_to_google_sheets_missing_credentials_file(sample_df):
    """
    Menguji raise FileNotFoundError jika file kredensial JSON tidak ditemukan.
    """
    with patch('utils.load.os.path.exists', return_value=False):
        with pytest.raises(FileNotFoundError):
            save_to_google_sheets(sample_df, spreadsheet_id="mock_id")

@patch('utils.load.os.path.exists', return_value=True)
def test_save_to_google_sheets_general_exception(mock_exists, sample_df):
    """
    Menguji pelemparan ulang Exception jika terjadi error saat memanggil API Google.
    """
    with patch('utils.load.service_account.Credentials.from_service_account_file', side_effect=Exception("Error koneksi Google API")):
        with pytest.raises(Exception):
            save_to_google_sheets(sample_df, spreadsheet_id="mock_id")
