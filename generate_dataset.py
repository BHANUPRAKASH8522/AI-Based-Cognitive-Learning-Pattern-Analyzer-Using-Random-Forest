import pandas as pd
import numpy as np

np.random.seed(42)

rows = 400
data = []

for _ in range(rows):
    
    response_time = np.random.uniform(5, 60)
    num_retries = np.random.randint(0, 5)
    mistake_frequency = np.random.uniform(0, 1)
    study_duration = np.random.uniform(1, 5)
    focus_score = np.random.randint(1, 10)
    engagement_score = np.random.randint(1, 10)

    # Label logic
    if response_time < 20 and mistake_frequency < 0.3 and focus_score > 7:
        learning_type = "Fast Learner"
    elif mistake_frequency > 0.6 or focus_score < 4:
        learning_type = "Needs Support"
    else:
        learning_type = "Average Learner"

    data.append([
        response_time,
        num_retries,
        mistake_frequency,
        study_duration,
        focus_score,
        engagement_score,
        learning_type
    ])

columns = [
    "response_time",
    "num_retries",
    "mistake_frequency",
    "study_duration",
    "focus_score",
    "engagement_score",
    "learning_type"
]

df = pd.DataFrame(data, columns=columns)
df.to_csv("final_student_learning_data.csv", index=False)

print("Dataset Generated Successfully!")