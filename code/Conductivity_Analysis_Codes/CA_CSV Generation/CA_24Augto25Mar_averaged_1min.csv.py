import pandas as pd
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Input and output CSV file paths
input_csv_file = "data/sample_conductivity_raw.csv"
output_csv_file_averaged = "data/sample_conductivity_1min.csv"

# Define the averaging interval (e.g., '1Min' for one minute, '5Min' for five minutes, '1H' for one hour)
averaging_interval = '1Min'

# ------------------------------
# MAIN EXECUTION
# ------------------------------
if __name__ == "__main__":
    logging.info(f"Reading data from: {input_csv_file}")
    try:
        df = pd.read_csv(input_csv_file)
        # Convert 'time' column to datetime
        df['time'] = pd.to_datetime(df['time'], format='mixed')
        # Sort the DataFrame by time (important for resampling)
        df = df.sort_values(by='time')
        df = df.set_index('time')

        logging.info(f"Averaging conductivity data over {averaging_interval} intervals...")
        # Resample the data by the specified interval and calculate the mean of the 'Conductivity'
        df_averaged = df['Conductivity'].resample(averaging_interval).mean().reset_index()

        logging.info(f"Averaged data has {len(df_averaged)} rows.")

        # Save the averaged data to a new CSV file
        df_averaged.to_csv(output_csv_file_averaged, index=False)
        logging.info(f"Averaged conductivity data saved to: {output_csv_file_averaged}")

    except FileNotFoundError:
        logging.error(f"Error: File not found at {input_csv_file}")
    except KeyError as e:
        logging.error(f"Error: Column not found in CSV: {e}")
    except ValueError as e:
        logging.error(f"Error converting 'time' column to datetime or during resampling: {e}")
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")