
from pathlib import Path
from collections import defaultdict
from datetime import date
import re
import subprocess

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

FOLDER_TOPICS = {
    "01-arrays-and-hashing": "Arrays & Hashing",
    "02-two-pointers": "Two Pointers",
    "03-sliding-window": "Sliding Window",
    "04-stack": "Stack",
    "05-binary-search": "Binary Search",
    "06-linked-list": "Linked Lists",
    "07-trees": "Trees",
    "08-heaps": "Heaps",
    "09-backtracking": "Backtracking",
    "10-tries": "Tries",
    "11-graphs": "Graphs",
    "12-dynamic-programming": "Dynamic Programming",
    "13-greedy": "Greedy",
    "14-intervals": "Intervals",
    "15-math-and-geometry": "Math & Geometry",
    "16-bit-manipulation": "Bit Manipulation",
}


def get_git_date(path):
    """Get the latest commit date for a problem folder."""
    try:
        result = subprocess.run(
            [
                "git", "log", "-1", "--format=%cs",
                "--", str(path.relative_to(ROOT))
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True
        )

        if result.stdout.strip():
            return result.stdout.strip()

    except (subprocess.CalledProcessError, FileNotFoundError):
        pass

    return date.today().isoformat()


def read_yaml_metadata(content):
    """Read the original YAML front matter format."""
    match = re.match(r"\A---\s*\n(.*?)\n---", content, re.S)

    if not match:
        return None

    metadata = {}

    for line in match.group(1).splitlines():
        if ":" not in line:
            continue

        key, value = line.split(":", 1)
        metadata[key.strip()] = (
            value.strip().strip('"').strip("'")
        )

    return metadata


def read_leetpush_metadata(content, folder):
    """Extract metadata from a standard LeetPush README."""

    title_match = re.search(
        r"^#\s*(?:\d+\.\s*)?(.+?)\s*$",
        content,
        re.M
    )

    difficulty_match = re.search(
        r"\*\*(Easy|Medium|Hard)\*\*",
        content,
        re.I
    )

    if not title_match or not difficulty_match:
        return None

    title = title_match.group(1).strip()
    difficulty = difficulty_match.group(1).capitalize()

    topic = FOLDER_TOPICS.get(folder.parent.name)

    if not topic:
        topic = folder.parent.name.replace("-", " ").title()

    return {
        "title": title,
        "difficulty": difficulty,
        "topic": topic,
    }


def discover_problems():
    problems = []
    seen = set()

    for readme in ROOT.rglob("README.md"):

        if readme.parent == ROOT:
            continue

        if any(
            part in {"templates", "scripts", ".github"}
            for part in readme.parts
        ):
            continue

        folder = readme.parent

        # Support both solution.py and LeetPush filenames.
        solutions = list(folder.glob("*.py"))

        if not solutions:
            continue

        content = readme.read_text(encoding="utf-8")

        # First try the original YAML metadata.
        metadata = read_yaml_metadata(content)

        if metadata:
            required = [
                "title", "difficulty", "topic", "date"
            ]

            if any(not metadata.get(key) for key in required):
                continue

        else:
            # Otherwise parse the LeetPush README.
            metadata = read_leetpush_metadata(
                content, folder
            )

            if not metadata:
                continue

            metadata["date"] = get_git_date(folder)

        if metadata["difficulty"] not in DIFFICULTIES:
            continue

        # Use the folder path to avoid duplicate counting.
        problem_id = folder.relative_to(ROOT).as_posix()

        if problem_id in seen:
            continue

        seen.add(problem_id)

        problems.append({
            **metadata,
            "path": problem_id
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
        lines.append(
            f"| {difficulty} | {totals[difficulty]} |"
        )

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

    for problem in problems:
        print(
            f"- {problem['title']} "
            f"({problem['difficulty']}, {problem['topic']})"
        )
