import pandas as pd
from prophet import Prophet
import mysql.connector
import matplotlib.pyplot as plt
from tqdm import tqdm
import logging
import os

# --- Configure Logging ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Database Connection Details ---
db_host = os.getenv("DB_HOST", "localhost")
db_user = os.getenv("DB_USER", "your_username")
db_password = os.getenv("DB_PASSWORD", "your_password")
db_name = os.getenv("DB_NAME", "your_database")

# --- Table Names and Column Names ---
data_table_name = "tds.mtc_sample"
time_column = "timestamp"
conductivity_column = "value"
data_item_id = "cc1"
forecast_table_name = "tds.mtc_sample_forecast"
tracking_table_name = "training_data_tracking"
model_version = "v1.0"

def get_last_training_timestamp(cursor):
    """Retrieves the last training timestamp from the tracking table."""
    query = f"SELECT last_training_timestamp FROM {tracking_table_name} LIMIT 1"
    cursor.execute(query)
    result = cursor.fetchone()
    if result:
        return result[0]
    return None

def update_last_training_timestamp(cursor, timestamp):
    """Updates the last training timestamp in the tracking table."""
    query = f"""
        INSERT INTO {tracking_table_name} (last_training_timestamp, model_version)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE
        model_version = %s
    """
    cursor.execute(query, (timestamp, model_version, model_version))

def save_forecast_to_db(cursor, forecast_df):
    """Saves the forecasted values to the database in batches with a progress bar."""
    logging.info("Inside save_forecast_to_db function:")
    logging.info(f"Total forecast points to save: {len(forecast_df)}")
    logging.info(f"Data types of forecast_df:\n{forecast_df.dtypes}")

    insert_query = f"""
        INSERT INTO {forecast_table_name} (ds, yhat, yhat_lower, yhat_upper)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
        yhat = VALUES(yhat),
        yhat_lower = VALUES(yhat_lower),
        yhat_upper = VALUES(yhat_upper)
        """

    total_to_save = len(forecast_df)
    batch_size = 500
    saved_count = 0

    with tqdm(total=total_to_save, desc="Saving Forecast") as pbar:
        for i in range(0, total_to_save, batch_size):
            batch = forecast_df[i:i + batch_size]
            data_to_insert = [
                (row['ds'], row['yhat'], row['yhat_lower'], row['yhat_upper'])
                for _, row in batch.iterrows()
            ]
            cursor.executemany(insert_query, data_to_insert)
            saved_count += len(batch)
            pbar.update(len(batch))

    logging.info("save_forecast_to_db function completed.")

def run_forecast_once():
    """Main function to fetch data, train, forecast, and save (runs once)."""
    logging.info("Running the forecast process (once)...")
    try:
        mydb = mysql.connector.connect(
            host=db_host,
            user=db_user,
            password=db_password,
            database=db_name)
        mycursor = mydb.cursor()

        # --- Load data from CSV ---
        csv_file_path = os.getenv("CONDUCTIVITY_CSV_PATH", "data/sample_conductivity_1min.csv")
        try:
            df_csv = pd.read_csv(csv_file_path)
            df_csv.rename(columns={'time': 'ds', 'Conductivity': 'y'}, inplace=True)
            df_csv['ds'] = pd.to_datetime(df_csv['ds'])
            logging.info(f"Loaded {len(df_csv)} data points from CSV.")
        except FileNotFoundError:
            df_csv = pd.DataFrame()
            logging.warning(f"CSV file not found at {csv_file_path}. Proceeding with MySQL data only.")
        except Exception as e:
            df_csv = pd.DataFrame()
            logging.error(f"Error loading CSV file: {e}. Proceeding with MySQL data only.")

        # --- Get the last training timestamp from MySQL ---
        last_training_time = get_last_training_timestamp(mycursor)
        logging.info(f"Last training timestamp from tracking table (MySQL): {last_training_time}")

        # --- Define the Query to Fetch Conductivity Data from MySQL ---
        query = f"""
            SELECT {time_column}, {conductivity_column}
            FROM {data_table_name}
            WHERE dataItemId = '{data_item_id}'
            ORDER BY {time_column}
        """
        if last_training_time:
            query = f"""
                SELECT {time_column}, {conductivity_column}
                FROM {data_table_name}
                WHERE dataItemId = '{data_item_id}'
                AND {time_column} > %s
                ORDER BY {time_column}
            """
            mycursor.execute(query, (last_training_time,))
        else:
            mycursor.execute(query)
            logging.info("Tracking table is empty. Fetching all historical data from MySQL for initial training.")

        df_mysql_raw = pd.DataFrame(mycursor.fetchall(), columns=['ds', 'y'])

        # --- Process MySQL Data ---
        df_mysql = pd.DataFrame()
        if not df_mysql_raw.empty:
            df_mysql_raw['ds'] = pd.to_datetime(df_mysql_raw['ds'])
            df_mysql_raw = df_mysql_raw.sort_values(by='ds')
            df_mysql_raw = df_mysql_raw.dropna(subset=['y', 'ds'])
            df_mysql = df_mysql_raw.set_index('ds').resample('1Min').mean().reset_index()
            df_mysql = df_mysql.rename(columns={'ds': 'ds', 'y': 'y'})
            df_mysql = df_mysql.dropna(subset=['y', 'ds'])
            logging.info(f"Processed {len(df_mysql)} 1-minute averages from MySQL.")

        # --- Combine CSV and MySQL Data ---
        df_combined = pd.DataFrame()
        if not df_csv.empty and not df_mysql.empty:
            df_combined = pd.concat([df_csv, df_mysql]).drop_duplicates(subset=['ds'], keep='last').sort_values(by='ds').reset_index(drop=True)
            logging.info(f"Combined {len(df_combined)} data points from CSV and MySQL.")
        elif not df_csv.empty:
            df_combined = df_csv.sort_values(by='ds').reset_index(drop=True)
            logging.info(f"Using {len(df_combined)} data points from CSV only.")
        elif not df_mysql.empty:
            df_combined = df_mysql.sort_values(by='ds').reset_index(drop=True)
            logging.info(f"Using {len(df_combined)} data points from MySQL only.")
        else:
            logging.warning("No data available from CSV or MySQL. Skipping training.")
            return

        df = df_combined.copy() # Use the combined data for training

        logging.info(f"Total data points used for training: {len(df)}")
        logging.info(f"Training data starts at: {df['ds'].min()}")
        logging.info(f"Training data ends at: {df['ds'].max()}")

        # --- Feature Engineering ---
        df['weekday'] = df['ds'].dt.dayofweek
        df['y_lag_1'] = df['y'].shift(1)
        df = df.dropna()

        # --- Initialize and Train the Prophet Model ---
        model = Prophet()
        model.add_regressor('weekday')
        model.add_regressor('y_lag_1')
        model.fit(df[['ds', 'y', 'weekday', 'y_lag_1']])

        # --- Create Future DataFrame for Forecasting ---
        last_date = df['ds'].max()
        future = pd.DataFrame({'ds': pd.date_range(start=last_date, periods=10 * 24 * 60 + 1, freq='min')})
        future = future[1:]
        future['weekday'] = future['ds'].dt.dayofweek
        future.loc[future.index[0], 'y_lag_1'] = df['y'].iloc[-1]

        total_iterations = len(future) - 1
        logging.info("Starting recursive forecasting loop:")
        for i in tqdm(range(1, len(future)), desc="Forecasting"):
            future.loc[future.index[i], 'y_lag_1'] = model.predict(future.iloc[i - 1:i][['ds', 'weekday', 'y_lag_1']])['yhat'].iloc[0]

        logging.info("The recursive forecasting loop finished.")

        # --- Generate Forecast ---
        forecast = model.predict(future[['ds', 'weekday', 'y_lag_1']])
        logging.info("--- Forecast DataFrame (first 5 rows) ---")
        logging.info(forecast.head())
        logging.info(f"Total forecast points generated: {len(forecast)}")

        # --- Plot Forecast ---
        fig1 = model.plot(forecast)
        plt.title('Forecast with Prophet')
        plt.xlabel('Timestamp')
        plt.ylabel('Conductivity')
        plt.show()

        fig2 = model.plot_components(forecast)
        plt.show()

        # --- Save Entire Forecast to MySQL ---
        logging.info("Attempting to save the entire forecast to database...")
        save_forecast_to_db(mycursor, forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']])
        try:
            mydb.commit()
            logging.info("Entire forecast saved to MySQL successfully.")
        except mysql.connector.Error as err:
            logging.error(f"Error during commit: {err}")

        # --- Update the last training timestamp ---
        latest_data_timestamp = df['ds'].max()
        update_last_training_timestamp(mycursor, latest_data_timestamp)
        mydb.commit()
        logging.info(f"Last training timestamp updated to: {latest_data_timestamp}.")
        logging.info(forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].head())

    except mysql.connector.Error as err:
        logging.error(f"Error during MySQL operations: {err}")
    except Exception as e:
        logging.error(f"Error during forecasting: {e}")
    finally:
        if 'mydb' in locals() and mydb.is_connected():
            mycursor.close()
            mydb.close()
            logging.info("MySQL connection closed.")

# --- Call the run_forecast_once function directly ---
if __name__ == "__main__":
    run_forecast_once()