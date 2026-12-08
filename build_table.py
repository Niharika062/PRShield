import pandas as pd
from pydriller import Repository

rows = []
for commit in Repository("flask").traverse_commits():
    files = [f.new_path or f.old_path for f in commit.modified_files]
    rows.append({
        "hash": commit.hash[:7],
        "author": commit.author.name,
        "date": commit.author_date,
        "message": commit.msg.split("\n")[0],
        "files_changed": len(files),
        "lines_added": commit.insertions,
        "lines_deleted": commit.deletions,
        "tests_changed": any("test" in (f or "").lower() for f in files),
    })
    if len(rows) == 100:
        break

df = pd.DataFrame(rows)
print(df.head(10))
print("Total rows:", len(df))
df.to_csv("commits.csv", index=False)
print("Saved to commits.csv")