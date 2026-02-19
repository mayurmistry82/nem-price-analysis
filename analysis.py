import pandas as pd
import requests
import zipfile
import io

def load_data(url):
    """
    Download a ZIP file from AEMO, extract nested ZIPs, find CSV, and load into DataFrame
    """
    print(f"Downloading data from: {url}")
    
    # Download the outer ZIP file
    response = requests.get(url)
    
    if response.status_code == 200:
        print("ZIP file downloaded successfully!")
    else:
        print(f"Failed to download. Status code: {response.status_code}")
        return None
    
    # Open the outer ZIP
    outer_zip = zipfile.ZipFile(io.BytesIO(response.content))
    file_list = outer_zip.namelist()
    print(f"Found {len(file_list)} files in outer ZIP")
    
    # Get the first inner ZIP file
    first_zip_name = file_list[0]
    print(f"Opening inner ZIP: {first_zip_name}")
    
    # Extract and open the inner ZIP
    inner_zip_data = outer_zip.read(first_zip_name)
    inner_zip = zipfile.ZipFile(io.BytesIO(inner_zip_data))
    
    # Find the CSV inside the inner ZIP
    inner_files = inner_zip.namelist()
    csv_file = [f for f in inner_files if f.endswith('.CSV')][0]
    print(f"Found CSV: {csv_file}")
    
    # Read the CSV
    with inner_zip.open(csv_file) as file:
        df = pd.read_csv(file, encoding='latin-1')  # Use latin-1 encoding for AEMO data
    
    print(f"Loaded {len(df)} rows of data")
    return df


# Use yesterday's date (2025, not 2026!)
url = "https://nemweb.com.au/Reports/Archive/Dispatch_SCADA/PUBLIC_DISPATCHSCADA_20260217.zip"

data = load_data(url)

if data is not None:
    print("\nFirst 5 rows:")
    print(data.head())
    print("\nColumn names:")
    print(data.columns.tolist())
