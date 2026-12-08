from pydriller import Repository

count = 0
for commit in Repository("flask").traverse_commits():
    print(commit.hash[:7], "|", commit.author.name, "|", commit.msg.split("\n")[0])
    print("   files changed:", len(commit.modified_files), "| lines added:", commit.insertions, "| lines deleted:", commit.deletions)
    count += 1
    if count == 5:
        break