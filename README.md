# Industrial IoT Data Pipeline and Coolant Conductivity Forecasting

This repository showcases an Industrial IoT data engineering and machine learning project developed as part of the Spring 2025 Purdue Vertically Integrated Projects program in collaboration with an industrial manufacturing partner.

The project focused on building a data pipeline for a CNC machine monitoring system and developing a forecasting workflow for coolant conductivity. The system integrates machine and sensor data using MTConnect and IO-Link, stores structured time-series data in a SQL database, and applies Python-based analytics and forecasting methods to support predictive maintenance decisions.

This public version is intended as a technical portfolio demonstrating capabilities in:

- Industrial IoT data ingestion
- MTConnect and IO-Link sensor integration
- Python-based data processing
- SQL database interaction
- Time-series analysis
- Machine learning model development and validation
- Manufacturing data visualization and monitoring workflows

Sensitive facility-specific information, credentials, private network addresses, and deployment access details have been removed from this public version.

---

## Project Overview

Modern manufacturing systems generate large volumes of operational data from machine controllers, edge devices, and external sensors. However, this data is often distributed across different protocols, devices, and software platforms.

This project addressed that challenge by creating a structured data pipeline for a CNC machine environment. The pipeline collected CNC and sensor data, converted it into a standardized MTConnect-compatible format, stored it in a SQL database, and enabled downstream analysis for monitoring and forecasting.

The primary predictive maintenance use case in this repository is coolant conductivity forecasting. Conductivity values are used as an indicator of coolant condition, and forecasting future conductivity trends can help support maintenance planning.

---

## My Contributions

My work focused on two connected parts of the project:

1. **Industrial data integration and pipeline development**
2. **Coolant conductivity forecasting and model validation**

### Data Integration and Pipeline

I worked on the data integration workflow used to collect and structure CNC machine and IO-Link sensor data.

Key work included:

- Supporting the MTConnect-based data architecture for machine and sensor monitoring
- Working with IO-Link sensor data from industrial devices
- Helping connect sensor data streams into an MTConnect-compatible format
- Supporting data ingestion into a SQL database
- Structuring time-series data for downstream analytics and forecasting
- Documenting the pipeline architecture and data flow

### Coolant Conductivity Forecasting

I developed and validated forecasting workflows for coolant conductivity data.

Key work included:

- Cleaning and preprocessing historical conductivity time-series data
- Aggregating raw sensor readings into analysis-ready intervals
- Building forecasting models in Python
- Evaluating model performance against validation data
- Analyzing residuals, autocorrelation, and prediction intervals
- Producing visualizations for model interpretation
- Preparing the forecasting workflow for integration with SQL-based data sources

---

## Technical Architecture

The project follows a typical Industrial IoT edge-data architecture:

```text
CNC Machine and IO-Link Sensors
        |
        v
IO-Link Master / Machine Data Source
        |
        v
MTConnect Adapter
        |
        v
MTConnect Agent
        |
        v
SQL Database
        |
        v
Python Analytics and Forecasting
        |
        v
Monitoring / Visualization Layer
```

The architecture was designed to support local industrial data collection and analysis while maintaining a standardized interface through MTConnect.

---

## Repository Structure

```text
.
├── code/
│   ├── MTConnect_App/
│   │   ├── MTConnect_Adapter/
│   │   ├── MTConnect_Agent/
│   │   └── MTConnect_Collector/
│   │
│   └── Conductivity_Analysis_Codes/
│       ├── CA_Prophet_Model.py
│       ├── CA_CSV Generation/
│       └── CA_Model Validation/
│
├── documents/
│   └── IO_Link_Interface_Sensors/
│
├── images/
│   ├── MTConnect/
│   ├── Conductivity_Analysis_Images/
│   └── grafana/
│
└── README.md
```

---

## Data Integration and Pipeline

The data pipeline was designed to collect operational data from a CNC machine and associated IO-Link sensors.

The system used MTConnect as the primary data integration standard. MTConnect provides a common format for representing manufacturing equipment data, making it easier to collect, organize, and consume machine information across different software tools.

### MTConnect Adapter

The MTConnect Adapter collects raw data from industrial data sources and converts it into an MTConnect-compatible stream.

In this project, the adapter was used to interface with sensor data and expose values in a format that could be consumed by an MTConnect Agent.

### MTConnect Agent

The MTConnect Agent acts as a middleware layer. It receives data from one or more adapters and makes the data available through a standardized HTTP/XML interface.

This allows downstream applications to request current machine and sensor values in a consistent structure.

### SQL Data Collection

A collector script was used to retrieve MTConnect data and store it in a SQL database.

The database layer supported:

- Historical data storage
- Time-series querying
- Data aggregation
- Forecasting model inputs
- Dashboard and monitoring workflows

<p align="center">
  <img src="images/grafana/makino_a81_grafana.png" alt="CNC machine monitoring dashboard showing current, coolant level, and coolant conductivity" width="90%">
</p>

<p align="center">
  Example monitoring dashboard for CNC machine telemetry, including current, coolant level, and coolant conductivity.
</p>

For the public version of this repository, database credentials and deployment-specific configuration values have been removed or generalized.

---

## Coolant Conductivity Forecasting

Coolant conductivity was selected as the primary forecasting target because it can provide useful information about coolant condition and maintenance timing.

The forecasting workflow included:

1. Historical data loading
2. Time-series cleaning
3. Timestamp parsing and alignment
4. One-minute interval aggregation
5. Model training
6. Forecast generation
7. Model validation
8. Residual and prediction interval analysis

### Forecasting Model

The project used Python-based time-series modeling to forecast future conductivity values.

The forecasting workflow was designed to support both historical CSV-based analysis and SQL-connected data retrieval.

### Model Validation

Model validation included several analysis steps:

- Forecast comparison against validation data
- Residual analysis
- Autocorrelation and partial autocorrelation analysis
- Prediction interval evaluation
- Error metric calculation
- Visualization of forecast behavior over time

These validation steps helped evaluate whether the model was suitable for practical maintenance planning.

<p align="center">
  <img src="images/Conductivity_Analysis_Images/Prediction%20Interval%20Analysis/Model_validation_1_prediction_interval.png" alt="Coolant conductivity forecast with 95 percent prediction interval" width="85%">
</p>

<p align="center">
  Forecasted coolant conductivity with a 95% prediction interval, used to evaluate uncertainty around maintenance-related conductivity trends.
</p>

---

## Example Outputs

The repository includes visual outputs related to:

- MTConnect architecture
- MTConnect Agent and Adapter operation
- Conductivity forecast validation
- Residual analysis
- ACF and PACF plots
- Prediction interval analysis
- Dashboard-style monitoring views

Example image directories:

```text
images/MTConnect/
images/Conductivity_Analysis_Images/
images/grafana/
```

---

## Technologies Used

### Programming and Data Analysis

- Python
- Pandas
- NumPy
- Matplotlib
- Statsmodels
- Prophet
- SQL connectors

### Industrial Data Systems

- MTConnect
- IO-Link
- Industrial sensor data
- CNC machine data
- Edge-based data collection

### Databases and Visualization

- MySQL
- SQL queries
- Grafana-style monitoring workflows

---

## Skills Demonstrated

This project demonstrates practical experience in:

- Building industrial data pipelines
- Working with real manufacturing sensor data
- Designing data ingestion workflows
- Integrating Python with SQL databases
- Processing time-series data
- Developing machine learning forecasting models
- Validating predictive models
- Creating technical documentation for engineering audiences
- Translating raw industrial data into actionable maintenance insights

---

## Public Repository Notice

This repository is a sanitized public portfolio version of an academic-industrial project.

The following information has been intentionally removed or generalized:

- Private IP addresses
- Usernames and passwords
- Facility network details
- Remote access information
- Internal deployment credentials
- Private operational details unrelated to the public technical showcase

The repository is intended to demonstrate technical approach, project architecture, and data-focused engineering work without exposing confidential or sensitive information.

---

## Project Context

This work was completed as part of the Spring 2025 Purdue Vertically Integrated Projects program in the area of AI and Industrial IoT.

The public version focuses specifically on the CNC machine data pipeline and coolant conductivity forecasting components that I contributed to directly.