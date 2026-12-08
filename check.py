import pandas as pd
from pydriller import Git

df = pd.read_csv("commits.csv")
gr = Git("flask")

for h in df[df["buggy"] == 1]["hash"]:
    commit = gr.get_commit(h)
    py_files = [f.new_path or f.old_path for f in commit.modified_files
                if (f.new_path or f.old_path or "").endswith(".py")]
    print(h, "| .py files touched:", py_files)