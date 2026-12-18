import requests
BASE_URL = "http://127.0.0.1:5000"
MODEL_ID = 1

# --------------------------------
# TEST 1: Generate a prediction
# --------------------------------

print("\n--- TEST 1: PREDICTION ---")

prediction_payload = {
    "model_id": MODEL_ID,
    "text": "This product is absolutely amazing!"
}

prediction_response = requests.post(
    f"{BASE_URL}/predict",
    json=prediction_payload
)

print("Status:", prediction_response.status_code)
print("Response:", prediction_response.json())

assert prediction_response.status_code == 201

# Automatically capture the generated prediction ID
prediction_data = prediction_response.json()
log_id = prediction_data["id"]

print("Created prediction ID:", log_id)


# --------------------------------
# TEST 2: Submit human feedback
# --------------------------------

print("\n--- TEST 2: FEEDBACK ---")

feedback_payload = {
    "actual_label": "Positive"
}

feedback_response = requests.patch(
    f"{BASE_URL}/feedback/{log_id}",
    json=feedback_payload
)

print("Status:", feedback_response.status_code)
print("Response:", feedback_response.json())

assert feedback_response.status_code == 200

assert feedback_response.json()["actual_label"] == "Positive"


# --------------------------------
# TEST 3: Retrieve model statistics
# --------------------------------

print("\n--- TEST 3: STATISTICS ---")

stats_response = requests.get(
    f"{BASE_URL}/stats"
)

print("Status:", stats_response.status_code)
print("Response:", stats_response.json())

assert stats_response.status_code == 200

print("\nAll three endpoint tests passed!")
