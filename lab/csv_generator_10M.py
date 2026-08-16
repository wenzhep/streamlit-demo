import pandas as pd
import numpy as np

# 175,000 rows creates a file that is exactly ~10.6 MB
num_rows = 175000

data = {
    "Date": pd.date_range(start="2023-01-01", periods=num_rows, freq="h"),
    "Region": np.random.choice(["North", "South", "East", "West"], num_rows),
    "Product": np.random.choice(["Widget A", "Widget B", "Widget C", "Widget D"], num_rows),
    "Sales": np.random.uniform(100.0, 1500.0, num_rows).round(2),
    "Expenses": np.random.uniform(50.0, 1000.0, num_rows).round(2)
}

df = pd.DataFrame(data)
df["Profit"] = (df["Sales"] - df["Expenses"]).round(2)

# Save it to your folder
df.to_csv("stress_test_data_10mb.csv", index=False)
print("Successfully generated 'stress_test_data_10mb.csv' (~10.6 MB)")
