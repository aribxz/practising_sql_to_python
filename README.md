# ML Prediction & Feedback Tracker

A Python Flask and PostgreSQL project for recording machine learning predictions, collecting actual feedback, and tracking model performance through SQL queries and Pandas.

## Overview

The ML Prediction & Feedback Tracker provides a simple backend system for monitoring machine learning predictions.

It records model predictions in a PostgreSQL database, allows users to submit actual labels as feedback, and calculates basic performance statistics for each registered model.

The current implementation uses a rule-based dummy prediction function. It can later be replaced with an actual trained machine learning model.

## Features

- **Prediction API:** Accepts input text and generates a prediction.
- **Prediction Logging:** Stores predictions and associated information in PostgreSQL.
- **Feedback Collection:** Allows actual labels to be submitted for existing predictions.
- **Model Performance Statistics:** Calculates total predictions, reviewed predictions, and correct predictions.
- **SQL Queries:** Uses JOINs, GROUP BY, COUNT, and conditional aggregation.
- **Pandas Integration:** Retrieves database records for analysis and accuracy calculations.
- **Environment Variables:** Keeps database credentials outside the application code.

## Tech Stack

- Python
- Flask
- PostgreSQL
- psycopg 3
- SQLAlchemy
- Pandas
- Requests
- python-dotenv

## Project Structure

```text
practising_sql_to_python/
│
├── app.py               # Flask API and prediction/feedback endpoints
├── db.py                # PostgreSQL connection helper
├── analytics.py         # Pandas analysis of prediction records
├── test.py              # API endpoint tests
├── requirements.txt     # Python dependencies
├── .env.example         # Example environment variables
├── .gitignore
└── README.md
```

## Database Design

The project uses two PostgreSQL tables.

### 1. models

Stores information about registered machine learning models.

| Column | Description |
|---|---|
| id | Primary key |
| model_name | Name of the model |
| version | Model version |

### 2. prediction_logs

Stores prediction records and actual feedback.

| Column | Description |
|---|---|
| id | Primary key |
| model_id | Foreign key referencing models.id |
| input_text | Original input |
| predicted_label | Model-generated prediction |
| actual_label | Actual label provided through feedback |
| created_at | Prediction timestamp |

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/aribxz/practising_sql_to_python.git
cd practising_sql_to_python
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ml_prediction_tracker
DB_USER=postgres
DB_PASSWORD=your_postgres_password
```

Replace the password with your local PostgreSQL password.

Never commit your actual `.env` file to GitHub. It is excluded by `.gitignore`.

### 5. Set up PostgreSQL

Create a PostgreSQL database named:

```text
ml_prediction_tracker
```

Run the following SQL commands inside that database:

```sql
CREATE TABLE models (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    version VARCHAR(50) NOT NULL
);

CREATE TABLE prediction_logs (
    id SERIAL PRIMARY KEY,
    model_id INTEGER NOT NULL,
    input_text TEXT NOT NULL,
    predicted_label VARCHAR(50) NOT NULL,
    actual_label VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_model
        FOREIGN KEY (model_id)
        REFERENCES models(id)
);
```

Add a model:

```sql
INSERT INTO models (model_name, version)
VALUES ('Sentiment Classifier', '1.0');
```

### 6. Test the database connection

With the virtual environment active and `.env` configured:

```bash
python -c "from db import get_connection; conn = get_connection(); print('Database connection successful'); conn.close()"
```

### 7. Run the Flask application

```bash
python app.py
```

The API should now be available at:

```text
http://127.0.0.1:5000/
```

## API Endpoints

### 1. Home

**GET** `/`

Checks whether the Flask API is running.

### 2. Make a Prediction

**POST** `/predict`

Example request:

```json
{
    "model_id": 1,
    "text": "This product is absolutely amazing!"
}
```

The endpoint generates a prediction and saves it in the `prediction_logs` table.

Returns the newly created prediction record.

### 3. Submit Feedback

**PATCH** `/feedback/<log_id>`

Example request:

```json
{
    "actual_label": "Positive"
}
```

Updates the actual label of an existing prediction.

Accepted labels:

- Positive
- Negative

### 4. Get Model Statistics

**GET** `/stats`

Returns statistics for registered models, including:

- Total predictions
- Reviewed predictions
- Correct predictions

## Testing the API

Keep the Flask application running in one terminal.

Open another terminal, activate the virtual environment, and execute:

```bash
python test.py
```

The test script checks:

1. Prediction creation.
2. Feedback submission.
3. Model statistics retrieval.

## Data Analysis with Pandas

Run:

```bash
python analytics.py
```

The analysis script retrieves prediction records from PostgreSQL and loads them into a Pandas DataFrame.

It calculates:

- Total reviewed predictions.
- Unreviewed predictions.
- Overall prediction accuracy.
- Accuracy for individual models.

Accuracy is calculated using:

```python
accuracy = (
    reviewed_df["predicted_label"]
    == reviewed_df["actual_label"]
).mean() * 100
```

Only reviewed predictions are included in the accuracy calculation.

## Security Considerations

- Database credentials are stored in environment variables.
- SQL queries use parameterized statements to reduce SQL injection risk.
- Database transactions are committed or rolled back appropriately.
- The application uses PostgreSQL foreign key constraints to maintain relationships between models and prediction records.

## Future Improvements

- Integrate an actual trained machine learning model.
- Add more prediction categories.
- Introduce authentication and authorization.
- Improve API input validation and error handling.
- Add automated testing with Pytest.
- Build a dashboard for visualizing model performance.
- Deploy the application to a cloud platform.

## Author

Created as a hands-on project to explore the integration of Python, Flask, PostgreSQL, SQL, and Pandas in a machine learning workflow.
