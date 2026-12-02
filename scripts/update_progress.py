
from pathlib import Path
from collections import defaultdict
import re

ROOT = Path(__file__).resolve().parent.parent
PROGRESS_FILE = ROOT / "progress.md"

TOPICS = [
    "Arrays & Hashing", "Two Pointers", "Sliding Window",
    "Stack", "Binary Search", "Linked Lists", "Trees",
    "Heaps", "Backtracking", "Tries", "Graphs",
    "Dynamic Programming", "Greedy", "Intervals",
    "Math & Geometry", "Bit Manipulation"
]

DIFFICULTIES = ["Easy", "Medium", "Hard"]


def read_metadata(readme):
    content = readme.read_text(encoding="utf-8")

    match = re.match(r"\A---\s*\n(.*?)\n---", content, re.S)

    if not match:
        raise ValueError(f"Missing YAML metadata: {readme}")

    metadata = {}

    for line in match.group(1).splitlines():
        if ":" not in line:
            continue

        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip().strip('"').strip("'")

    return metadata


def discover_problems():
    problems = []

    for readme in ROOT.rglob("README.md"):
        if readme.parent == ROOT:
            continue

        if "templates" in readme.parts or "scripts" in readme.parts:
            continue

        solution = readme.parent / "solution.py"

        if not solution.is_file():
            continue

        metadata = read_metadata(readme)

        required = ["title", "difficulty", "topic", "date"]
        missing = [key for key in required if not metadata.get(key)]

        if missing:
            raise ValueError(
                f"{readme}: missing metadata {missing}"
            )

        if metadata["difficulty"] not in DIFFICULTIES:
            raise ValueError(
                f"{readme}: invalid difficulty"
            )

        problems.append({
            **metadata,
            "path": readme.parent.relative_to(ROOT).as_posix()
        })

    return problems


def generate_progress(problems):
    counts = defaultdict(lambda: defaultdict(int))

    for problem in problems:
        counts[problem["topic"]][problem["difficulty"]] += 1

    totals = {
        difficulty: sum(
            counts[topic][difficulty] for topic in counts
        )
        for difficulty in DIFFICULTIES
    }

    total = sum(totals.values())

    lines = [
        "# LeetCode Progress Tracker",
        "",
        "> Automatically generated from documented solutions.",
        "",
        "## Overall Statistics",
        "",
        "| Metric | Count |",
        "|---|---:|",
    ]

    for difficulty in DIFFICULTIES:
        lines.append(f"| {difficulty} | {totals[difficulty]} |")

    lines += [
        f"| **Total Solved** | **{total}** |",
        "",
        "## Progress by Topic",
        "",
        "| Topic | Easy | Medium | Hard | Total |",
        "|---|---:|---:|---:|---:|",
    ]

    all_topics = list(dict.fromkeys(
        TOPICS + sorted(counts.keys())
    ))

    for topic in all_topics:
        values = [
            counts[topic][difficulty]
            for difficulty in DIFFICULTIES
        ]
        topic_total = sum(values)

        lines.append(
            f"| {topic} | {values[0]} | {values[1]} "
            f"| {values[2]} | {topic_total} |"
        )

    lines.append(
        f"| **Total** | **{totals['Easy']}** "
        f"| **{totals['Medium']}** "
        f"| **{totals['Hard']}** | **{total}** |"
    )

    lines += [
        "",
        "## Recently Documented Problems",
        "",
        "| Problem | Topic | Difficulty | Date |",
        "|---|---|---|---|",
    ]

    for problem in sorted(
        problems,
        key=lambda p: p["date"],
        reverse=True
    ):
        link = f"{problem['path']}/README.md"
        lines.append(
            f"| [{problem['title']}]({link}) "
            f"| {problem['topic']} "
            f"| {problem['difficulty']} "
            f"| {problem['date']} |"
        )

    lines += [
        "",
        "---",
        "",
        "_Last generated automatically by GitHub Actions._",
        ""
    ]

    return "\n".join(lines)


if __name__ == "__main__":
    problems = discover_problems()
    PROGRESS_FILE.write_text(
        generate_progress(problems),
        encoding="utf-8"
    )
    print(f"Updated progress.md: {len(problems)} problems")
