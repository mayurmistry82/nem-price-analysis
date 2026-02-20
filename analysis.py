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
    
    #Create an empty list to store each interval's data
    all_dataframes = []

    #Loop through all inner ZIPs (not just the first one)
    for i, inner_zip_name in enumerate(file_list):
        #Show progress every 50 intervals so we know its working
        if i % 50 == 0:
            print(f"Processing interval {i+1}/{len(file_list)}...")

        # Extract and open the inner Zip
        inner_zip_data = outer_zip.read(inner_zip_name)
        inner_zip = zipfile.ZipFile(io.BytesIO(inner_zip_data))

        # Find the CSV inside
        inner_files = inner_zip.namelist()
        csv_file = [f for f in inner_files if f.endswith('.CSV')][0]
        
        # Read the CSV into a dataframe
        with inner_zip.open(csv_file) as file:
            df = pd.read_csv(file, encoding='latin-1')
            all_dataframes.append(df)

    # Combine all dataframes into one big Dataframe
    combined_df = pd.concat(all_dataframes, ignore_index=True)

    print(f"Successfully loaded fully day: {len(combined_df)} total rows")
    return combined_df
    


# Test  with one day
url = "https://nemweb.com.au/Reports/Archive/Dispatch_SCADA/PUBLIC_DISPATCHSCADA_20260217.zip"

data = load_data(url)

if data is not None:
    print("\nFirst 5 rows:")
    print(data.head())
    print("\nLast 5 rows:")
    print(data.tail())
    print(f"\nTotal rows: {len(data)}")
