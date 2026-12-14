import re, sys, os

# Skip the results-table check on the template (upstream) repo's own pushes:
# the master README is intentionally blank; students' forks fill it in.
branch = os.environ.get("GITHUB_REF_NAME", "")
repo_full = os.environ.get("GITHUB_REPOSITORY", "")
TEMPLATE_REPO = "ivycollegiate-development/apcyber-u1-password-strength-lab"
if repo_full == TEMPLATE_REPO and branch == "main":
    print(f"template repo push ({repo_full}@{branch}) — skipping results-table check")
    sys.exit(0)

md = open("README.md").read()

# Only rows inside the real results table count. The worked example in the
# instructions is also a numbered pipe row, so scanning the whole file counted
# it as a student answer (a filled table reported 9/8).
lines = md.splitlines()
best = (-1, None)
for i, line in enumerate(lines):
    if not re.match(r"^\|\s*#\s*\|\s*Algorithm\s*\|", line, re.I):
        continue
    count = 0
    for follow in lines[i + 1:]:
        if not follow.strip().startswith("|"):
            break
        if re.match(r"^\|\s*\d+\s*\|", follow):
            count += 1
    if count > best[0]:
        best = (count, i)

table_rows = []
if best[1] is not None:
    for line in lines[best[1] + 1:]:
        if not line.strip().startswith("|"):
            break
        if re.match(r"^\|\s*\d+\s*\|", line):
            table_rows.append(line)

if len(table_rows) < 8:
    print(f"FAIL: expected 8 numbered result rows, found {len(table_rows)}")
    sys.exit(1)
answered = 0
for line in table_rows:
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    # cells: [#][algo][cracked?][password][stage][time]
    if len(cells) >= 3 and cells[2].lower().strip("`*'\"") in ("yes", "no"):
        answered += 1
print(f"answered rows (yes/no filled): {answered}/8")
if answered < 8:
    print("FAIL: fill in the Cracked? column (yes/no) for all 8 rows")
    sys.exit(1)
print("PASS: results table complete")
