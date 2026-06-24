import pandas as pd
from prophet import Prophet
import matplotlib.pyplot as plt
import numpy as np
from statsmodels.graphics.tsaplots import plot_acf

# --- Configuration ---
csv_file_path = "data/sample_conductivity_1min.csv" #
train_end_date = '2025-02-28'
predict_start_date = '2025-03-01'
predict_end_date_str = '2025-03-08'

# --- Load Data and Prepare Features ---
try:
    df = pd.read_csv(csv_file_path)
    df = df.rename(columns={'time': 'ds', 'Conductivity': 'y'})
    df['ds'] = pd.to_datetime(df['ds'])
    df['weekday'] = df['ds'].dt.dayofweek
    df['y_lag_1'] = df['y'].shift(1)
    train_df = df[df['ds'] <= train_end_date].copy().dropna()
    actual_march_df = df[(df['ds'] >= predict_start_date) & (df['ds'] <= predict_end_date_str)].copy()
    future = pd.DataFrame(pd.date_range(start=predict_start_date, end=predict_end_date_str, freq='min'), columns=['ds'])
    future['weekday'] = future['ds'].dt.dayofweek
    future_with_actual_y = pd.merge(future, actual_march_df[['ds', 'y']], on='ds', how='left')
    future_with_actual_y['y_lag_1'] = future_with_actual_y['y'].shift(1)
    future_with_regressors = future_with_actual_y.dropna()
except FileNotFoundError:
    print(f"Error: CSV file not found at '{csv_file_path}'")
    exit()
except Exception as e:
    print(f"Error loading CSV file: {e}")
    exit()

# --- Train the Prophet Model ---
model = Prophet()
model.add_regressor('weekday')
model.add_regressor('y_lag_1')
model.fit(train_df[['ds', 'y', 'weekday', 'y_lag_1']])

# --- Make Predictions for the Evaluation Period ---
forecast = model.predict(future_with_regressors[['ds', 'weekday', 'y_lag_1']])

# --- Merge Actual and Forecasted Values ---
merged_df = pd.merge(actual_march_df, forecast[['ds', 'yhat']], on='ds', how='inner')
merged_df = merged_df.dropna(subset=['y', 'yhat'])

if not merged_df.empty:
    # --- Calculate Residuals ---
    residuals = merged_df['y'] - merged_df['yhat']

    # --- 1. Plot Residuals Over Time ---
    plt.figure(figsize=(15, 6))
    plt.plot(merged_df['ds'], residuals)
    plt.title('Residuals Over Time')
    plt.xlabel('Time')
    plt.ylabel('Residual')
    plt.axhline(y=0, color='r', linestyle='--')
    plt.grid(True)
    plt.show()

    # --- 2. Histogram of Residuals ---
    plt.figure(figsize=(8, 6))
    plt.hist(residuals, bins=50, edgecolor='black')
    plt.title('Histogram of Residuals')
    plt.xlabel('Residual Value')
    plt.ylabel('Frequency')
    plt.grid(True)
    plt.show()

    # --- 3. ACF of Residuals ---
    plt.figure(figsize=(12, 6))
    plot_acf(residuals, lags=100)  # Check for autocorrelation in residuals
    plt.title('ACF of Residuals')
    plt.xlabel('Lag (in minutes)')
    plt.ylabel('Autocorrelation')
    plt.grid(True)
    plt.show()

    # --- 4. Q-Q Plot of Residuals (Optional - requires statsmodels) ---
    from statsmodels.graphics.gofplots import qqplot
    plt.figure(figsize=(8, 6))
    qqplot(residuals, line='s')
    plt.title('Q-Q Plot of Residuals')
    plt.xlabel('Theoretical Quantiles (Normal Distribution)')
    plt.ylabel('Sample Quantiles (Residuals)')
    plt.grid(True)
    plt.show()

else:
    print("No overlapping data to calculate residuals.")