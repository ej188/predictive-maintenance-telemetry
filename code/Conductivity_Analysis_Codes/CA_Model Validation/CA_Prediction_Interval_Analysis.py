import pandas as pd
from prophet import Prophet
import matplotlib.pyplot as plt

# --- Configuration ---
csv_file_path = "data/sample_conductivity_1min.csv"
train_end_date = '2025-02-28'
predict_start_date = '2025-03-01'
predict_end_date_str = '2025-03-08'
confidence_interval = 0.95  # You can adjust this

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

# --- Train the Prophet Model with Confidence Interval ---
model = Prophet(interval_width=confidence_interval)
model.add_regressor('weekday')
model.add_regressor('y_lag_1')
model.fit(train_df[['ds', 'y', 'weekday', 'y_lag_1']])

# --- Make Predictions with Prediction Intervals ---
forecast = model.predict(future_with_regressors[['ds', 'weekday', 'y_lag_1']])

# --- Merge Forecast with Actual Values ---
merged_forecast = pd.merge(actual_march_df, forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']], on='ds', how='inner')
merged_forecast = merged_forecast.dropna(subset=['y', 'yhat', 'yhat_lower', 'yhat_upper'])

if not merged_forecast.empty:
    # --- Calculate Coverage ---
    within_interval = (merged_forecast['y'] >= merged_forecast['yhat_lower']) & (merged_forecast['y'] <= merged_forecast['yhat_upper'])
    coverage = within_interval.mean()
    print(f"\nCoverage of {confidence_interval*100}% Prediction Interval: {coverage:.4f}")

    # --- Plot Forecast with Prediction Intervals ---
    plt.figure(figsize=(15, 8))
    plt.plot(merged_forecast['ds'], merged_forecast['y'], color='red', label='Actual Conductivity')
    plt.plot(merged_forecast['ds'], merged_forecast['yhat'], color='blue', label='Forecast')
    plt.fill_between(merged_forecast['ds'], merged_forecast['yhat_lower'], merged_forecast['yhat_upper'], color='gray', alpha=0.3, label=f'{confidence_interval*100}% Prediction Interval')
    plt.xlabel('Time')
    plt.ylabel('Conductivity')
    plt.title('Forecast with Prediction Intervals')
    plt.legend()
    plt.grid(True)
    plt.show()

    # --- Calculate Interval Width ---
    interval_width = (merged_forecast['yhat_upper'] - merged_forecast['yhat_lower']).mean()
    print(f"Average Width of Prediction Interval: {interval_width:.4f}")

else:
    print("No overlapping data for prediction interval evaluation.")