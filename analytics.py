import os
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL

load_dotenv()

database_url = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(database_url)

query = """
            SELECT p.id, m.model_name, m.version, p.input_text, p.predicted_label,
            p.actual_label, p.created_at

            FROM prediction_logs p

            JOIN models m
                ON p.model_id = m.id

            ORDER BY p.created_at DESC;
        """

df = pd.read_sql_query(query, engine)
print(df.head())
print("Dataset shape:", df.shape)
print(df.info())

reviewed = df["actual_label"].notna().sum() #notna identifies values that arent NULL
unreviewed = df["actual_label"].isna().sum() #isna identifies missing values.

print("Reviewed predictions:", reviewed)
print("Unreviewed predictions:", unreviewed)

reviewed_df = df.dropna(subset=["actual_label"])

if len(reviewed_df) > 0:
    accuracy = (
        reviewed_df["predicted_label"]
        == reviewed_df["actual_label"]
    ).mean() * 100

    print(f"Prediction accuracy: {accuracy:.2f}%")

else:
    print("No reviewed predictions available yet.")

for model_name, group in df.groupby("model_name"):

    reviewed_group = group.dropna(
        subset=["actual_label"]
    )

    if len(reviewed_group) > 0:

        accuracy = (
            reviewed_group["predicted_label"]
            == reviewed_group["actual_label"]
        ).mean() * 100

        print(
            f"{model_name}: {accuracy:.2f}% accuracy"
        )

    else:
        print(f"{model_name}: No reviewed predictions")