import joblib

numbers = [10, 20, 30, 40, 50]

joblib.dump(numbers, "numbers.joblib")

loaded = joblib.load("numbers.joblib")

print(loaded)
