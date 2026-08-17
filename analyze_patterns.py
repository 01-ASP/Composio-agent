import json
from collections import Counter

with open("results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

successes = [r for r in results if "error" not in r]

print(f"Analyzing {len(successes)} successfully researched apps\n")

print("=== AUTH METHOD DISTRIBUTION ===")
auth_counter = Counter()
for r in successes:
    auth = r.get("auth_method", "unknown")
    auth_counter[auth] += 1
for auth, count in auth_counter.most_common(15):
    print(f"{auth}: {count}")

print("\n=== ACCESS TYPE (self-serve vs gated) ===")
access_counter = Counter(r.get("access_type", "unknown") for r in successes)
for access, count in access_counter.most_common():
    pct = 100 * count / len(successes)
    print(f"{access}: {count} ({pct:.0f}%)")

print("\n=== ACCESS TYPE BY CATEGORY ===")
by_category = {}
for r in successes:
    cat = r.get("category", "unknown")
    access = r.get("access_type", "unknown")
    by_category.setdefault(cat, Counter())[access] += 1

for cat, counter in sorted(by_category.items()):
    total = sum(counter.values())
    gated = counter.get("gated", 0)
    self_serve = counter.get("self-serve", 0)
    print(f"{cat}: {self_serve}/{total} self-serve, {gated}/{total} gated")

print("\n=== BUILDABILITY VERDICT ===")
build_counter = Counter(r.get("buildability_verdict", "unknown") for r in successes)
for verdict, count in build_counter.most_common():
    pct = 100 * count / len(successes)
    print(f"{verdict}: {count} ({pct:.0f}%)")

print("\n=== HAS MCP ===")
mcp_counter = Counter(r.get("has_mcp", "unknown") for r in successes)
for status, count in mcp_counter.most_common():
    pct = 100 * count / len(successes)
    print(f"{status}: {count} ({pct:.0f}%)")

print("\n=== COMMON BUILDABILITY BLOCKERS ===")
blockers = [r.get("buildability_blocker", "") for r in successes if r.get("buildability_blocker")]
print(f"{len(blockers)} apps have a stated blocker. Sample of blockers:")
for b in blockers[:15]:
    print(f"- {b}")

print("\n=== EASY WINS (self-serve + buildable=yes) ===")
easy_wins = [r for r in successes if r.get("access_type") == "self-serve" and r.get("buildability_verdict") == "yes"]
print(f"{len(easy_wins)} apps are self-serve AND verdict=yes:")
for r in easy_wins:
    print(f"- {r.get('app_name')} ({r.get('category')})")

print("\n=== GATED APPS (need outreach/partnership) ===")
gated = [r for r in successes if r.get("access_type") == "gated"]
print(f"{len(gated)} apps are gated:")
for r in gated:
    print(f"- {r.get('app_name')} ({r.get('category')}) - {r.get('access_evidence', '')[:80]}")