import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from prophet import Prophet
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# --- Configuration ---
csv_file_path = "data/sample_conductivity_1min.csv"  # <--- Update this to your file
train_end_date = '2025-02-01'
predict_start_date = '2025-02-02'
predict_end_date_str = '2025-02-15'

# --- 1. Load Data from CSV ---
try:
    df = pd.read_csv(csv_file_path)
    df = df.rename(columns={'time': 'ds', 'Conductivity': 'y'})
    df['ds'] = pd.to_datetime(df['ds'])
except FileNotFoundError:
    print(f"Error: CSV file not found at '{csv_file_path}'")
    exit()
except Exception as e:
    print(f"Error loading CSV file: {e}")
    exit()

# --- 2. Create the 'weekday' Feature ---
df['weekday'] = df['ds'].dt.dayofweek  # Monday=0, Sunday=6

# --- 3. Create the Lagged 'y' Feature (AR(1)) ---
df['y_lag_1'] = df['y'].shift(1)

# --- 4. Prepare Training Data (Up to February) ---
train_df = df[df['ds'] <= train_end_date].copy().dropna()  # Drop rows with NaN introduced by shift

# --- 5. Train Prophet Model with 'weekday' and 'y_lag_1' Regressors ---
model = Prophet()
model.add_regressor('weekday')
model.add_regressor('y_lag_1')
model.fit(train_df[['ds', 'y', 'weekday', 'y_lag_1']])

# --- 6. Create Future DataFrame for Prediction (March) ---
future = pd.DataFrame(pd.date_range(start=predict_start_date, end=predict_end_date_str, freq='min'), columns=['ds'])
future['weekday'] = future['ds'].dt.dayofweek

# --- 7. Prepare Lagged 'y' for Future Predictions ---
actual_march_df = df[(df['ds'] >= predict_start_date) & (df['ds'] <= predict_end_date_str)].copy()
future_with_actual_y = pd.merge(future, actual_march_df[['ds', 'y']], on='ds', how='left')
future_with_actual_y['y_lag_1'] = future_with_actual_y['y'].shift(1)
future_with_regressors = future_with_actual_y.dropna() # Drop the first row with NaN lag

# --- 8. Make Predictions for March ---
forecast = model.predict(future_with_regressors[['ds', 'weekday', 'y_lag_1']])

# --- 9. Extract Actual March Data for Evaluation ---
actual_march_to_evaluate = actual_march_df[actual_march_df['ds'].isin(forecast['ds'])]

# --- 10. Plot Historical Data and March Forecast ---
plt.figure(figsize=(15, 8))
plt.plot(df['ds'], df['y'], color='gray', alpha=0.7, label='Historical Conductivity (Aug 2024 - Feb 2025)')
plt.plot(forecast['ds'], forecast['yhat'], color='blue', label='Forecasted Conductivity (March with AR(1))')
plt.plot(actual_march_to_evaluate['ds'], actual_march_to_evaluate['y'], color='red', linestyle='--', label='Actual Conductivity (March)')
plt.xlabel('Time')
plt.ylabel('Conductivity')
plt.title('Historical Conductivity and March Forecast (Prophet with Weekday & AR(1))')
plt.legend()
plt.grid(True)
plt.show()

# --- 11. Calculate and Print Statistical Metrics ---
merged_df = pd.merge(actual_march_to_evaluate, forecast[['ds', 'yhat']], on='ds', how='inner')

if not merged_df.empty:
    y_true = merged_df['y']
    y_pred = merged_df['yhat']

    mse = mean_squared_error(y_true, y_pred)
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_true, y_pred)
    mpe = np.mean((y_true - y_pred) / y_true) * 100
    mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100

    print(f"\n--- Performance Metrics for Forecast up to {predict_end_date_str} (Prophet with Weekday & AR(1)) ---")
    print(f"Mean Squared Error (MSE): {mse:.4f}")
    print(f"Mean Absolute Error (MAE): {mae:.4f}")
    print(f"Root Mean Squared Error (RMSE): {rmse:.4f}")
    print(f"R-squared (R²): {r2:.4f}")
    print(f"Mean Percentage Error (MPE): {mpe:.4f}%")
    print(f"Mean Absolute Percentage Error (MAPE): {mape:.4f}%")
else:
    print("\n--- No overlapping data between actual and forecast for metric calculation ---")