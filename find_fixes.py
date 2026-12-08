import pandas as pd

df = pd.read_csv("commits.csv")

keywords = ["fix", "bug", "error", "crash", "issue", "problem"]
df["is_fix"] = df["message"].str.lower().str.contains("|".join(keywords))

print(df["is_fix"].value_counts())
print()
print(df[df["is_fix"]][["hash", "message"]].head(10))

df.to_csv("commits.csv", index=False)
print("Updated commits.csv")