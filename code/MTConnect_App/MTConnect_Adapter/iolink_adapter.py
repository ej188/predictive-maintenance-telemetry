# MTConnet adapter sample for ME597 Lab5

import sys
import time
from data_item import Event, Sample # load data_item package
from mtconnect_adapter import Adapter # load mtconnect_adapter package
from tds_iolink import sample_data # load sample_data function from tds_iolink module



class MTConnectAdapter(object): # MTConnect adapter object

    def __init__(self, host, port): # init of MTconnectAdapter class
        # MTConnect adapter connection info
        self.host = host # host arg of adapter
        self.port = port # port arg of adapter
        self.adapter = Adapter((host, port))

        # Sampling 16 process variables (dataItem id is defined in Device.xml)

        self.c1 = Sample('c1') # self.c1 takes 'c1' sample data item id.
        self.adapter.add_data_item(self.c1) # adding self.c1 in adapter

        self.cl1 = Sample('cl1') # self.cl1 takes 'cl1' sample data item id.
        self.adapter.add_data_item(self.cl1) # adding self.cl1 in adapter

        self.cc1 = Sample('cc1') # self.cc1 takes 'cc1' sample data item id.
        self.adapter.add_data_item(self.cc1) # adding self.cc1 in adapter

        self.ct1 = Sample('ct1') # self.ct1 takes 'ct1' sample data item id.
        self.adapter.add_data_item(self.ct1) # adding self.ct1 in adapter

        self.cp1 = Sample('cp1') # self.cp1 takes 'cp1' sample data item id.
        self.adapter.add_data_item(self.cp1) # adding self.cp1 in adapter

        self.cp2 = Sample('cp2') # self.cp2 takes 'cp2' sample data item id.    
        self.adapter.add_data_item(self.cp2) # adding self.cp2 in adapter

        self.vr1 = Sample('vr1') # self.vr1 takes 'vr1' sample data item id.
        self.adapter.add_data_item(self.vr1) # adding self.vr1 in adapter

        self.ap1 = Sample('ap1') # self.ap1 takes 'ap1' sample data item id.
        self.adapter.add_data_item(self.ap1) # adding self.ap1 in adapter

        self.ar1 = Sample('ar1') # self.ar1 takes 'ar1' sample data item id.
        self.adapter.add_data_item(self.ar1) # adding self.ar1 in adapter

        self.vt1 = Sample('vt1') # self.t1 takes 't1' sample data item id.
        self.adapter.add_data_item(self.vt1) # adding self.t1 in adapter

        self.cr1 = Sample('cr1') # self.cr1 takes 'cr1' sample data item id.
        self.adapter.add_data_item(self.cr1) # adding self.cr1 in adapter

        self.vr2 = Sample('vr2') # self.vr2 takes 'vr2' sample data item id.
        self.adapter.add_data_item(self.vr2) # adding self.vr2 in adapter

        self.ap2 = Sample('ap2') # self.ap2 takes 'ap2' sample data item id.
        self.adapter.add_data_item(self.ap2) # adding self.ap2 in adapter

        self.ar2 = Sample('ar2') # self.ar2 takes 'ar2' sample data item id.
        self.adapter.add_data_item(self.ar2) # adding self.ar2 in adapter

        self.vt2 = Sample('vt2') # self.vt2 takes 'vt2' sample data item id.
        self.adapter.add_data_item(self.vt2) # adding self.vt2 in adapter

        self.cr2 = Sample('cr2') # self.cr2 takes 'cr2' sample data item id.
        self.adapter.add_data_item(self.cr2) # adding self.cr2 in adapter

        # Event data (availability)
        self.makino_avail = Event('makino_a81_ifm_avail')
        self.adapter.add_data_item(self.makino_avail)
        
        # Start MTConnect
        self.adapter.start()
        self.adapter.begin_gather() # does not do anything, just a placeholder
        self.makino_avail.set_value("AVAILABLE")
        self.adapter.complete_gather()
        self.adapter_stream()

    def adapter_stream(self):
        while True:
            try:
                sensor_data = sample_data() # retrieve 21 process variables from io-link master as a dictionary
                
                self.adapter.begin_gather() # start to collection

                # Set values of 16 process variables

                self.c1.set_value(str(sensor_data["current"])) # set SAMPLE value of c1 (transducer current) data item
                self.cl1.set_value(str(sensor_data["coolant_level"])) # set SAMPLE value of cl1 (coolant_level) data item
                self.cc1.set_value(str(sensor_data["coolant_conductivity"])) # set SAMPLE value of cc1 (coolant_conductivity) data item
                self.ct1.set_value(str(sensor_data["coolant_temp"])) # set SAMPLE value of ct1 (coolant_temp) data item
                self.cp1.set_value(str(sensor_data["coolant_pressure_out"])) # set SAMPLE value of cp1 (coolant_pressure_out) data item
                self.cp2.set_value(str(sensor_data["coolant_pressure_in"])) # set SAMPLE value of cp2 (coolant_pressure_in) data item
                self.vr1.set_value(str(sensor_data["v_rms_1"])) # set SAMPLE value of vr1 (v_rms_1) data item
                self.ap1.set_value(str(sensor_data["a_peak_1"])) # set SAMPLE value of ap1 (a_peak_1) data item
                self.ar1.set_value(str(sensor_data["a_rms_1"])) # set SAMPLE value of ar1 (a_rms_1) data item
                self.vt1.set_value(str(sensor_data["temp_1"])) # set SAMPLE value of vt1 (temp_1) data item
                self.cr1.set_value(str(sensor_data["crest_1"])) # set SAMPLE value of cr1 (crest_1) data item
                self.vr2.set_value(str(sensor_data["v_rms_2"])) # set SAMPLE value of vr2 (v_rms_2) data item
                self.ap2.set_value(str(sensor_data["a_peak_2"])) # set SAMPLE value of ap2 (a_peak_2) data item
                self.ar2.set_value(str(sensor_data["a_rms_2"])) # set SAMPLE value of ar2 (a_rms_2) data item
                self.vt2.set_value(str(sensor_data["temp_2"])) # set SAMPLE value of vt2 (temp_2) data item
                self.cr2.set_value(str(sensor_data["crest_2"])) # set SAMPLE value of cr2 (crest_2) data item

                time.sleep(1) # wait for 1 seconds

            except KeyboardInterrupt: # To stop MTConnect adapter, Ctrl + c
                print("Stopping MTConnect...")
                self.adapter.stop() # Stop adapter thread
                sys.exit() # Terminate Python

            except Exception as e:
                print("Error: {}".format(e))
                print("Retrying in 1 second...")
                time.sleep(1)

## ====================== MAIN ======================
if __name__ == "__main__":
    
    # start MTConnect Adapter
    MTConnectAdapter('0.0.0.0', 7878) # Args: host ip, port number
