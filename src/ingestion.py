import os
import pandas as pd

def load_data(file_path: str) -> pd.DataFrame:
    """
    Load data from a CSV or Excel file.
    
    Parameters:
    file_path (str): Path to the raw data file.
    
    Returns:
    pd.DataFrame: Raw data loaded into a Pandas DataFrame.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"The specified data file does not exist: {file_path}")
        
    _, ext = os.path.splitext(file_path.lower())
    
    try:
        if ext == '.csv':
            print(f"Ingesting CSV file: {file_path}")
            # Ingesting with keep_default_na=False might be too strict or loose; standard pandas na values are fine.
            # We want to keep all raw text to clean it in cleaning.py
            df = pd.read_csv(file_path)
        elif ext in ['.xlsx', '.xls']:
            print(f"Ingesting Excel file: {file_path}")
            df = pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file format '{ext}'. Only CSV and Excel (.xlsx, .xls) are supported.")
        
        print(f"Successfully loaded {len(df)} rows and {len(df.columns)} columns.")
        return df
        
    except Exception as e:
        print(f"Error during ingestion of {file_path}: {str(e)}")
        raise e
