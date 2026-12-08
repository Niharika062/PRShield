import pandas as pd
from pydriller import Git

df = pd.read_csv("commits.csv")
gr = Git("flask")

fix_hashes = df[df["is_fix"]]["hash"].tolist()
buggy_hashes = set()

for h in fix_hashes:
    commit = gr.get_commit(h)
    for f in commit.modified_files:
        path = f.new_path or f.old_path or ""
        if not path.endswith(".py"):
            continue  # only trace Python code files
        result = gr.get_commits_last_modified_lines(commit, modification=f)
        for p, hashes in result.items():
            for bh in hashes:
                buggy_hashes.add(bh[:7])

df["buggy"] = df["hash"].isin(buggy_hashes).astype(int)

print(df["buggy"].value_counts())
print()
print(df[df["buggy"] == 1][["hash", "message"]])

df.to_csv("commits.csv", index=False)
print("Updated commits.csv")