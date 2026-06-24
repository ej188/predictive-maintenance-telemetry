import requests
import datetime
import time
import os

URL = os.getenv("IOLINK_MASTER_URL", "http://localhost:80/")

# Function to read process data from a specific port of the IO-Link master
def read_process_data(url, port):       

        body = {
                "code":"request",
                "cid":-1,
                "adr":f"/iolinkmaster/port[{port}]/iolinkdevice/pdin/getdata",
        }

        req = requests.post(url=url, json=body)
        data_json = req.json() 
        value = data_json['data']['value'] # returned data from Io-Link master in hex

        return value

# Function to process vibration sensor data (model VBB020 Status B)
def vibration_sensor(value):
        v_rms = round(int(value[0:4], base=16) * 0.0001, ndigits=2) # v_Rms in m/s
        a_peak = round(int(value[8:12], base=16) * 0.1, ndigits=2) # a_Peak in m/s2
        a_rms = round(int(value[16:20], base=16) * 0.1, ndigits=2) # a_Rms in m/s2
        temperature_c = round(int(value[24:28], base=16) * 0.1, ndigits=2) # Temperature in C 
        crest = round(int(value[32:36], base=16) * 0.1, ndigits=2) # Crest with no units

        temperature_f = 32 + temperature_c * 9 / 5

        return v_rms, a_peak, a_rms, temperature_f, crest


# Function to process current transformer data
def current_transformer(value):
        adc_reading = round(int(value[:4],16)*0.001, ndigits=2) # adc reading in mA (4-20 mA range) which comes from DP2200 analog sensor
        
        ct_reading = round((200.0/16)*(adc_reading-4), ndigits=2) # current transformer reading in A (0-200 A range) which comes from ZJF056 current transducer
        
        return adc_reading, ct_reading

# Function to process level sensor data (model LR7000)
def level_sensor(value):
        level_cm = round(int(value[0:3], base=16) * 0.1, ndigits=2) # coolant level in cm 

        level_in = round(level_cm / 2.538, 3)

        return level_in

# Function to process conductivity sensor data (model LDL100)
def conductivity_sensor(value):
        conductivity = int(value[0:8], base=16) # conductivity in µS/m
        temperature_c = round(int(value[12:20], base=16) * 0.1, ndigits=2) # temperature in C

        temperature_f = 32 + temperature_c * 9 / 5

        return conductivity, temperature_f

# Function to process pressure sensor data (model PN7694)
def pressure_sensor(value):
        pressure = int(value[0:4], base=16) >> 2 # remove two least significant bits (not associated with pressure)

        if pressure & (1 << 13): # Check if the 14th bit is set (negative pressure)
                pressure = pressure - (1 << 14) # Convert to signed 14-bit integer by subtracting 16384 (2^14)

        pressure_bar = round(pressure * 0.01, 2)  # pressure measurement in bar
        pressure_psi = round(pressure_bar * 14.5048, 3)  # pressure measurement in psi

        return pressure_psi 

prev_time = time.time()

def sample_data():
        global prev_time

        # current utc time and date info
        timestamp_str = datetime.datetime.now(tz=datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + 'Z'

        # sensor time
        current_time = time.time()
        sampling_period = round(current_time-prev_time, 3)
        prev_time = current_time

        try: 
        # Read data from sensors
                adc_reading, current = current_transformer(read_process_data(url=URL, port=2))
                coolant_level = level_sensor(read_process_data(url=URL, port=3))
                coolant_conductivity, coolant_temp = conductivity_sensor(read_process_data(url=URL, port=4))
                coolant_pressure_out = pressure_sensor(read_process_data(url=URL, port=5))
                coolant_pressure_in = pressure_sensor(read_process_data(url=URL, port=6))
                v_rms_1, a_peak_1, a_rms_1, temp_1, crest_1 = vibration_sensor(read_process_data(url=URL, port=7))
                v_rms_2, a_peak_2, a_rms_2, temp_2, crest_2 = vibration_sensor(read_process_data(url=URL, port=8))

                # Print sensor data to console
                print("Timestamp = {}".format(timestamp_str))
                print("------Makino sensor data------")
                print("Current={} A, ADC reading={} mA, Coolant level={} in, Coolant conductivity={} µS/m, Coolant temperature={} F, Coolant pressure out={} psi, Coolant pressure in={} psi, v_Rms_1={} m/s, a_Peak_1={} m/s2, a_Rms_1={} m/s2, Temperature_1={} F, Crest_1={}, v_Rms_2={} m/s, a_Peak_2={} m/s2, a_Rms_2={} m/s2, Temperature_2={} F, Crest_2={}".format(current, adc_reading, coolant_level, coolant_conductivity, coolant_temp, coolant_pressure_out, coolant_pressure_in, v_rms_1, a_peak_1, a_rms_1, temp_1, crest_1, v_rms_2, a_peak_2, a_rms_2, temp_2, crest_2))
                print("Sampling period = {} sec".format(sampling_period))
                print()

                sensor_data = {
                        # "timestamp": timestamp_str,
                        # "sampling_period": sampling_period,
                        "current": current,
                        # "adc_reading": adc_reading,
                        "coolant_level": coolant_level,
                        "coolant_conductivity": coolant_conductivity,
                        "coolant_temp": coolant_temp,
                        "coolant_pressure_out": coolant_pressure_out,
                        "coolant_pressure_in": coolant_pressure_in,
                        "v_rms_1": v_rms_1,
                        "a_peak_1": a_peak_1,
                        "a_rms_1": a_rms_1,
                        "temp_1": temp_1,
                        "crest_1": crest_1,
                        "v_rms_2": v_rms_2,
                        "a_peak_2": a_peak_2,
                        "a_rms_2": a_rms_2,
                        "temp_2": temp_2,
                        "crest_2": crest_2,
                }
                return sensor_data

        except Exception as e:
                print("Error reading data from IO-Link master: {}".format(e))

                sensor_data = {
                        # "timestamp": timestamp_str,
                        # "sampling_period": sampling_period,
                        "current": "UNAVAILABLE",
                        # "adc_reading": "UNAVAILABLE",
                        "coolant_level": "UNAVAILABLE",
                        "coolant_conductivity": "UNAVAILABLE",
                        "coolant_temp": "UNAVAILABLE",
                        "coolant_pressure_out": "UNAVAILABLE",
                        "coolant_pressure_in": "UNAVAILABLE",
                        "v_rms_1": "UNAVAILABLE",
                        "a_peak_1": "UNAVAILABLE",
                        "a_rms_1": "UNAVAILABLE",
                        "temp_1": "UNAVAILABLE",
                        "crest_1": "UNAVAILABLE",
                        "v_rms_2": "UNAVAILABLE",
                        "a_peak_2": "UNAVAILABLE",
                        "a_rms_2": "UNAVAILABLE",
                        "temp_2": "UNAVAILABLE",
                        "crest_2": "UNAVAILABLE"
                }

                return sensor_data

if __name__ == "__main__":
        sample_data()
