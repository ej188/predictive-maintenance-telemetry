import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.tsa.stattools import acf, pacf
import numpy as np

# --- Configuration ---
csv_file_path = "data/sample_conductivity_1min.csv" # <--- Update this to your file

try:
    # --- 1. Load Data from CSV ---
    df = pd.read_csv(csv_file_path)
    df = df.rename(columns={'time': 'ds', 'Conductivity': 'y'})
    df['ds'] = pd.to_datetime(df['ds'])

    # --- 2. Set 'ds' as index and sort ---
    if not df.index.is_monotonic_increasing or not isinstance(df.index, pd.DatetimeIndex):
        df = df.set_index('ds').sort_index()

    # --- 3. Calculate and Plot ACF ---
    num_lags = 3 * 24 * 60  # 3 days in minutes
    acf_values = acf(df['y'].dropna(), nlags=num_lags)
    lags = np.arange(num_lags + 1)

    plt.figure(figsize=(16, 8))
    plt.plot(lags, acf_values)
    plt.title('Autocorrelation Function (ACF) of Conductivity (Up to 3 Days)')
    plt.xlabel('Lag (in minutes)')
    plt.ylabel('Autocorrelation')
    plt.grid(True)
    plt.xlim(0, num_lags)
    plt.show()

    # --- 4. Calculate and Plot PACF ---
    num_lags_pacf_test = 100  # Reduced number of lags for testing
    pacf_values = pacf(df['y'].dropna(), nlags=num_lags_pacf_test, method='ywa')
    lags = np.arange(num_lags_pacf_test + 1)

    plt.figure(figsize=(16, 8))
    plt.plot(lags, pacf_values)
    plt.title('Partial Autocorrelation Function (PACF) of Conductivity (Up to {} Minutes)'.format(num_lags_pacf_test))
    plt.xlabel('Lag (in minutes)')
    plt.ylabel('Partial Autocorrelation')
    plt.grid(True)
    plt.xlim(0, num_lags_pacf_test)
    plt.show()

except FileNotFoundError:
    print(f"Error: CSV file not found at '{csv_file_path}'")
except Exception as e:
    print(f"Error loading CSV file: {e}")