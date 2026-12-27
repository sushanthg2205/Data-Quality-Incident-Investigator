

\# Data Quality Incident Investigator



\### AI-Assisted Data Validation, Root Cause Analysis \& Incident Monitoring on AWS



An end-to-end data quality monitoring project that detects data issues across customer, order, and sales datasets, investigates their root causes, recommends corrective actions, and presents results through an interactive Streamlit dashboard.



The project is designed with AWS integration in mind, including Amazon S3, AWS Lambda, Step Functions, EventBridge, SNS, CloudWatch, and Amazon Bedrock.



\## Business Problem



Poor-quality data can cause incorrect business reports, failed operations, customer issues, and unreliable decisions.



Organizations need a centralized solution to:



\- Detect missing, duplicate, and invalid data.

\- Identify the root cause of data quality incidents.

\- Understand business impact and incident priority.

\- Recommend corrective actions.

\- Monitor incidents and communicate important failures.



\## Solution



The Data Quality Incident Investigator provides a Python-based data quality pipeline that validates multiple datasets, generates incidents, investigates them, and produces structured reports.



An interactive Streamlit dashboard allows users to explore data quality metrics and investigate individual incidents.



\## Architecture



```text

Customer / Order / Sales CSV Files

&#x20;             |

&#x20;             v

&#x20;      Data Ingestion

&#x20;             |

&#x20;             v

&#x20;    Data Quality Engine

&#x20;             |

&#x20;             v

&#x20;      Incident Detection

&#x20;             |

&#x20;             v

&#x20;     Root Cause Analysis

&#x20;             |

&#x20;             v

&#x20;      Investigation Agent

&#x20;             |

&#x20;      +------+------+

&#x20;      |             |

&#x20;      v             v

&#x20; Local Rules    Amazon Bedrock

&#x20;      |          (Optional)

&#x20;      +------+------+

&#x20;             |

&#x20;             v

&#x20;      Incident Reports

&#x20;             |

&#x20;      +------+------+

&#x20;      |             |

&#x20;      v             v

&#x20; Streamlit       Notifications

&#x20; Dashboard       SNS / Local

&#x20;             |

&#x20;             v

&#x20;      Monitoring

&#x20;    CloudWatch / Local

```



\## Technology Stack



| Category | Technologies |

|---|---|

| Programming | Python 3.11 |

| Data Processing | Pandas, NumPy |

| Data Validation | Custom Python validation rules |

| AI Integration | Amazon Bedrock, Boto3 |

| Cloud Storage | Amazon S3 |

| Serverless | AWS Lambda |

| Orchestration | AWS Step Functions |

| Event Processing | Amazon EventBridge |

| Notifications | Amazon SNS |

| Monitoring | Amazon CloudWatch |

| Dashboard | Streamlit, Plotly |

| Testing | Pytest |

| Code Quality | Ruff |

| CI/CD | GitHub Actions |



\## Project Features



\### 1. Multi-Dataset Ingestion



Generates and processes three datasets:



\- Customers

\- Orders

\- Sales



\### 2. Data Quality Validation



Detects issues such as:



\- Missing customer email addresses

\- Invalid phone numbers

\- Duplicate customer and order IDs

\- Missing customer references

\- Invalid order amounts and statuses

\- Missing sales amounts and products

\- Duplicate sales transaction IDs

\- Invalid transaction dates



\### 3. Centralized Quality Engine



Processes all datasets and generates:



\- Total records

\- Affected records

\- Incident counts

\- Dataset-level quality scores

\- Overall quality score

\- Severity summaries



\### 4. Root Cause Investigation



Enriches incidents with:



\- Root cause

\- Business impact

\- Recommended corrective action

\- Investigation priority



\### 5. AI Integration



Supports two investigation modes:



\- Local: rule-based investigation for development and testing.

\- Bedrock: optional Amazon Bedrock integration when AWS credentials and model access are configured.



\*\*Note:\*\* Local mode uses predefined investigation rules. It does not perform live generative AI inference.



\### 6. AWS Integration Components



Includes AWS-ready integration modules and definitions for:



\- Amazon S3 storage

\- AWS Lambda handler

\- Step Functions workflow definition

\- EventBridge event pattern

\- Amazon SNS notifications

\- CloudWatch monitoring



These components have been tested locally or with mocks. Actual AWS deployment and live service execution are not yet performed.



\### 7. Interactive Dashboard



The Streamlit dashboard provides:



\- Overall data quality KPIs

\- Dataset quality comparisons

\- Incident severity visualization

\- Common data quality issues

\- Dataset, severity, and priority filters

\- Individual incident investigation details

\- Root cause and corrective recommendations



\## Sample Project Results



| Metric | Result |

|---|---:|

| Total datasets | 3 |

| Total records | 450 |

| Affected records | 41 |

| Total incidents | 41 |

| Overall quality score | 90.89% |

| High severity incidents | 23 |

| Medium severity incidents | 18 |



\### Dataset Quality



| Dataset | Records | Incidents | Quality Score |

|---|---:|---:|---:|

| Customers | 100 | 12 | 88.00% |

| Orders | 200 | 15 | 92.50% |

| Sales | 150 | 14 | 90.67% |



\## Project Structure



```text

Data-Quality-Incident-Investigator/

|

├── .github/

│   └── workflows/

│       └── ci.yml

|

├── data/

│   ├── customers.csv

│   ├── orders.csv

│   └── sales.csv

|

├── infrastructure/

│   └── lambda/

│       └── handler.py

|

├── reports/

│   ├── incident\_report.json

│   └── ai\_investigated\_incident\_report.json

|

├── src/

│   ├── ingestion/

│   ├── validation/

│   ├── investigation/

│   ├── agents/

│   ├── notifications/

│   └── aws/

|

├── tests/

|

├── workflows/

│   ├── incident\_investigation\_workflow.asl.json

│   └── eventbridge\_event\_pattern.json

|

├── app.py

├── requirements.txt

├── pyproject.toml

├── .env.example

└── README.md

```



\## Local Setup



\### 1. Clone the repository



```bash

git clone https://github.com/YOUR\_USERNAME/Data-Quality-Incident-Investigator.git

cd Data-Quality-Incident-Investigator

```



\### 2. Create a virtual environment



```bash

python -m venv venv

```



\### 3. Activate the environment



Windows PowerShell:



```powershell

.\\venv\\Scripts\\Activate.ps1

```



\### 4. Install dependencies



```bash

pip install -r requirements.txt

```



\### 5. Configure environment variables



```powershell

Copy-Item .env.example .env

```



The default configuration uses local providers. AWS credentials are not required for local execution.



\### 6. Generate sample datasets



```bash

python -m src.ingestion.generate\_datasets

```



\### 7. Run data quality validation



```bash

python -m src.validation.quality\_engine

```



\### 8. Run incident investigation



```bash

python -m src.agents.investigation\_agent

```



\### 9. Launch the dashboard



```bash

streamlit run app.py

```



Open:



http://localhost:8501



\## Run Tests



```bash

python -m pytest -v

```



\## Run Code Quality Checks



```bash

ruff check .

```



\## Continuous Integration



GitHub Actions is configured to:



1\. Set up Python 3.11.

2\. Install project dependencies.

3\. Run Ruff code-quality checks.

4\. Execute the Pytest test suite.



\## Configuration



Environment variables are documented in `.env.example`.



Important settings include:



\- `AI\_PROVIDER`: local or bedrock

\- `STORAGE\_PROVIDER`: local or s3

\- `NOTIFICATION\_PROVIDER`: local or sns

\- `MONITORING\_PROVIDER`: local or AWS-backed monitoring configuration

\- `AWS\_REGION`: AWS region

\- `BEDROCK\_MODEL\_ID`: Bedrock model identifier

\- `S3\_BUCKET\_NAME`: S3 bucket name

\- `SNS\_TOPIC\_ARN`: SNS topic ARN



Do not commit your actual `.env` file or AWS credentials.



\## Current Implementation Status



| Component | Status |

|---|---|

| Dataset generation | Implemented |

| Data quality validation | Implemented |

| Root cause investigation | Implemented |

| Local investigation agent | Implemented |

| Bedrock client integration | Implemented, not live-tested |

| Local object storage | Implemented |

| S3 integration | Implemented, not live-tested |

| Lambda-compatible handler | Implemented and locally tested |

| Step Functions definition | Created and locally validated |

| EventBridge pattern | Created and locally tested |

| Local notifications | Implemented |

| SNS integration | Implemented, not live-tested |

| Local monitoring | Implemented |

| CloudWatch integration | Implemented, not live-tested |

| Streamlit dashboard | Implemented |

| Automated tests | Implemented |

| Ruff checks | Configured |

| GitHub Actions workflow | Created, awaiting GitHub execution |

| AWS deployment | Not yet performed |



\## Future Improvements



\- Deploy the complete architecture using AWS CloudFormation.

\- Configure EventBridge to trigger Step Functions.

\- Enable live Amazon Bedrock investigations.

\- Store incident history in a persistent database.

\- Add incremental data ingestion.

\- Add automated data remediation.

\- Implement production alerting and monitoring.


## Project Screenshots

### 1. Dashboard Overview
![Dashboard Overview](screenshots/01-dashboard-overview.webp)

### 2. Dataset Quality Summary
![Dataset Quality Summary](screenshots/02-dataset-quality.webp)

### 3. Incident Severity Analysis
![Incident Severity Analysis](screenshots/03-incident-severity.webp)

### 4. Incident Investigation Explorer
![Incident Investigation Explorer](screenshots/04-incident-explorer.webp)

### 5. Root Cause and Recommendations
![Root Cause and Recommendations](screenshots/05-root-cause-investigation.webp)

### 6. Automated Test Results
![Automated Test Results](screenshots/06-test-results.webp)


\## Author



\*\*Sushanth Gundati\*\*



GitHub: https://github.com/sushanthg2205



LinkedIn: https://www.linkedin.com/in/sushanth-reddy114703276/
