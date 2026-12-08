import pandas as pd
from pydriller import Repository, Git

MAX_COMMITS = 1500   # start with 1500; raise it later for more data

rows = []
author_count = {}
file_count = {}

print("Step 1: reading commits...")
for commit in Repository("flask").traverse_commits():
    files = [f.new_path or f.old_path or "" for f in commit.modified_files]
    py_files = [f for f in files if f.endswith(".py")]

    msg = commit.msg.split("\n")[0]
    low = msg.lower()
    keywords = ["fix", "bug", "error", "crash", "issue", "problem"]
    is_fix = any(k in low for k in keywords) and "typo" not in low and len(py_files) > 0

    exp = author_count.get(commit.author.name, 0)
    prev = sum(file_count.get(f, 0) for f in files)

    rows.append({
        "hash": commit.hash[:7],
        "author": commit.author.name,
        "date": commit.author_date,
        "message": msg,
        "files_changed": len(files),
        "lines_added": commit.insertions,
        "lines_deleted": commit.deletions,
        "tests_changed": any("test" in f.lower() for f in files),
        "author_experience": exp,
        "prev_changes": prev,
        "is_fix": is_fix,
    })

    author_count[commit.author.name] = exp + 1
    for f in files:
        file_count[f] = file_count.get(f, 0) + 1

    if len(rows) % 100 == 0:
        print("  read", len(rows), "commits")
    if len(rows) == MAX_COMMITS:
        break

df = pd.DataFrame(rows)

print("Step 2: labeling buggy commits (this is the slow part)...")
gr = Git("flask")
buggy_hashes = set()
fixes = df[df["is_fix"]]["hash"].tolist()

for i, h in enumerate(fixes):
    commit = gr.get_commit(h)
    for f in commit.modified_files:
        path = f.new_path or f.old_path or ""
        if not path.endswith(".py"):
            continue
        result = gr.get_commits_last_modified_lines(commit, modification=f)
        for p, hashes in result.items():
            for bh in hashes:
                buggy_hashes.add(bh[:7])
    if (i + 1) % 25 == 0:
        print("  traced", i + 1, "of", len(fixes), "fixes")

df["buggy"] = df["hash"].isin(buggy_hashes).astype(int)

print()
print("Total commits:", len(df))
print(df["buggy"].value_counts())
df.to_csv("dataset.csv", index=False)
print("Saved to dataset.csv")