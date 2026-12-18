from flask import Flask, jsonify, request
from db import get_connection
app = Flask(__name__)

@app.route("/", methods=["GET"]) # Creates prediction and stores them.
def home():
    return jsonify({
        "message": "ML Prediction & Feedback Tracker API is running!"
    })

def predict_text(text):
    positive_words = [
            "love",
            "great",
            "excellent",
            "happy",
            "amazing",
            "wonderful"
        ]

    text = text.lower()

    for word in positive_words:
        if word in text:
            return "Positive"

    return "Negative"

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()

    model_id = data.get("model_id")
    text = data.get("text")

    if not model_id or not text:
        return jsonify({
            "error" : "model_id and text are required"
        }), 400

    prediction_label = predict_text(text)

    connection = get_connection()

    try:
        with connection.cursor() as cursor: # Cursor is like a pointer inside your database.
            cursor.execute(
                """
                    INSERT INTO prediction_logs (model_id, input_text, predicted_label)
                    VALUES (%s, %s, %s)

                    RETURNING id, model_id, input_text, predicted_label, actual_label, created_at
                """,

                (model_id, text, prediction_label) # These are the values of %s above.
            )

            new_prediction = cursor.fetchone() # Gets the newly created row and returns it as json.

        connection.commit()

        if not new_prediction:
            return jsonify({"error": "Failed to save prediction"}), 500

        return jsonify({
            "id": new_prediction[0],
            "model_id": new_prediction[1],
            "input_text": new_prediction[2],
            "predicted_label": new_prediction[3],
            "actual_label": new_prediction[4],
            "created_at": new_prediction[5].isoformat() 
        }), 201

    except Exception as error:
        connection.rollback()

        return jsonify({
            "error": str(error)
        }), 500

    finally:
        connection.close()

@app.route("/feedback/<int:log_id>", methods=["PATCH"]) # Records human feedback.
def update_feedback(log_id):
    data = request.get_json()

    actual_label = data.get("actual_label")

    if actual_label not in ["Positive", "Negative"]:
        return jsonify({
            "error": "actual_label must be Positive or Negative"
        }), 400

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                    UPDATE prediction_logs
                    SET actual_label = %s
                    WHERE id = %s
                    
                    RETURNING id, model_id, input_text, predicted_label, actual_label, created_at
                """,
                (actual_label, log_id)
            )

            updated_prediction = cursor.fetchone()

        connection.commit()

        if updated_prediction is None:
            return jsonify({
                "error": "Prediction log not found"
            }), 404
        
        return jsonify({
                    "id": updated_prediction[0],
                    "model_id": updated_prediction[1],
                    "input_text": updated_prediction[2],
                    "predicted_label": updated_prediction[3],
                    "actual_label": updated_prediction[4],
                    "created_at": updated_prediction[5].isoformat()
                }), 200

    except Exception as error:
        connection.rollback()

        return jsonify({
            "error": str(error)
        }), 500

    finally:
        connection.close()

@app.route("/stats", methods=["GET"])
def get_stats():
    connection = get_connection()

    try: 
        with connection.cursor() as cursor:
            cursor.execute(
                """ 
                    SELECT m.id, m.model_name, m.version,

                    COUNT(p.id) AS total_predictions, 
                    COUNT(p.actual_label) AS reviewed_count,
                    COUNT (
                        CASE 
                            WHEN p.predicted_label = p.actual_label
                            THEN 1
                        END 
                    ) AS correct_count

                    FROM models m
                    LEFT JOIN prediction_logs p
                        ON m.id = p.model_id
                    
                    GROUP BY m.id, m.model_name, m.version
                    ORDER BY m.id;
                """
            )
                       
            results = cursor.fetchall()

        stats = []

        for row in results:
            stats.append({
                "model_id": row[0],
                "model_name": row[1],
                "version": row[2],
                "total_predictions": row[3],
                "reviewed_count": row[4],
                "correct_count": row[5]
            })

        return jsonify(stats), 200

    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 500

    finally:
        connection.close()

if __name__ == "__main__":
    app.run(debug=True)