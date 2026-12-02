
from pathlib import Path
from collections import defaultdict
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parent.parent
PROGRESS_FILE = ROOT / "progress.md"
CONFIG_FILE = ROOT / "progress_config.json"

TOPICS = [
    "Arrays & Hashing",
    "Two Pointers",
    "Sliding Window",
    "Stack",
    "Binary Search",
    "Linked Lists",
    "Trees",
    "Heaps",
    "Backtracking",
    "Tries",
    "Graphs",
    "Dynamic Programming",
    "Greedy",
    "Intervals",
    "Math & Geometry",
    "Bit Manipulation",
]

DIFFICULTIES = ["Easy", "Medium", "Hard"]

FOLDER_TOPICS = {
    "01-arrays-and-hashing": "Arrays & Hashing",
    "02-two-pointers": "Two Pointers",
    "03-sliding-window": "Sliding Window",
    "04-stack": "Stack",
    "05-binary-search": "Binary Search",
    "06-linked-list": "Linked Lists",
    "06-linked-lists": "Linked Lists",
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


def load_config():
    defaults = {
        "default_topic_target": 40,
        "topic_targets": {},
        "activity_days": 30,
        "timezone": "Asia/Kolkata",
        "recent_problems_limit": 10,
    }

    if CONFIG_FILE.is_file():
        with CONFIG_FILE.open(encoding="utf-8") as file:
            supplied = json.load(file)
        defaults.update(supplied)

    return defaults


CONFIG = load_config()
TIMEZONE = ZoneInfo(CONFIG["timezone"])


def today_local():
    return datetime.now(TIMEZONE).date()


def safe_date(value, fallback=None):
    try:
        return date.fromisoformat(str(value)).isoformat()
    except (TypeError, ValueError):
        return fallback or today_local().isoformat()


def git_solution_date(solution):
    """
    Return the date the solution file was first added to Git,
    converted to the configured timezone.
    """
    relative_path = solution.relative_to(ROOT).as_posix()

    try:
        result = subprocess.run(
            [
                "git",
                "log",
                "--diff-filter=A",
                "-1",
                "--format=%cI",
                "--",
                relative_path,
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )

        timestamp = result.stdout.strip()

        if timestamp:
            committed_at = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            )

            return committed_at.astimezone(
                TIMEZONE
            ).date().isoformat()

    except (
        subprocess.CalledProcessError,
        FileNotFoundError,
        ValueError,
    ):
        pass

    # Fallback for local runs or unavailable Git history.
    modified = datetime.fromtimestamp(
        solution.stat().st_mtime,
        tz=TIMEZONE,
    )

    return modified.date().isoformat()


def read_yaml_metadata(content):
    match = re.match(
        r"\A---\s*\n(.*?)\n---",
        content,
        re.S,
    )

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
    title_match = re.search(
        r"^#\s*(?:\d+\.\s*)?(.+?)\s*$",
        content,
        re.M,
    )

    difficulty_match = re.search(
        r"\*\*(Easy|Medium|Hard)\*\*",
        content,
        re.I,
    )

    if not title_match or not difficulty_match:
        return None

    topic = FOLDER_TOPICS.get(folder.parent.name)

    if not topic:
        return None

    return {
        "title": title_match.group(1).strip(),
        "difficulty": difficulty_match.group(1).capitalize(),
        "topic": topic,
    }


def discover_problems():
    problems = []
    seen = set()

    for readme in ROOT.rglob("README.md"):
        folder = readme.parent

        if folder == ROOT:
            continue

        if any(
            part in {"templates", "scripts", ".github"}
            for part in folder.parts
        ):
            continue

        solutions = sorted(
            path for path in folder.glob("*.py")
            if path.name != "__init__.py"
        )

        if not solutions:
            continue

        content = readme.read_text(encoding="utf-8")

        metadata = read_yaml_metadata(content)

        if metadata:
            required = [
                "title",
                "difficulty",
                "topic",
            ]

            if any(not metadata.get(key) for key in required):
                continue

        else:
            metadata = read_leetpush_metadata(
                content,
                folder,
            )

            if not metadata:
                continue

        difficulty = metadata.get("difficulty", "").capitalize()

        if difficulty not in DIFFICULTIES:
            continue

        solution = solutions[0]
        problem_path = folder.relative_to(ROOT).as_posix()

        if problem_path in seen:
            continue

        seen.add(problem_path)

        # YAML date is retained when supplied.
        # LeetPush date comes from the solution's first Git commit.
        problem_date = metadata.get("date")

        if not problem_date:
            problem_date = git_solution_date(solution)
        else:
            problem_date = safe_date(problem_date)

        problems.append({
            "title": metadata["title"],
            "difficulty": difficulty,
            "topic": metadata["topic"],
            "date": problem_date,
            "path": problem_path,
        })

    return problems


def topic_target(topic):
    targets = CONFIG.get("topic_targets", {})

    target = targets.get(
        topic,
        CONFIG["default_topic_target"],
    )

    try:
        return max(1, int(target))
    except (TypeError, ValueError):
        return 40


def progress_bar(percentage, width=20):
    filled = min(
        width,
        int(percentage / 100 * width + 0.5),
    )

    return "█" * filled + "░" * (width - filled)


def calculate_streaks(activity_dates):
    if not activity_dates:
        return 0, 0

    ordered = sorted(activity_dates)

    longest = 1
    current_run = 1

    for previous, current in zip(ordered, ordered[1:]):
        if current == previous + timedelta(days=1):
            current_run += 1
        else:
            current_run = 1

        longest = max(longest, current_run)

    today = today_local()
    latest = ordered[-1]

    if latest not in {today, today - timedelta(days=1)}:
        return 0, longest

    current_streak = 1

    for previous, current in zip(
        reversed(ordered[:-1]),
        reversed(ordered[1:]),
    ):
        if current - previous == timedelta(days=1):
            current_streak += 1
        else:
            break

    return current_streak, longest


def generate_difficulty_chart(totals):
    nonzero = [
        (difficulty, totals[difficulty])
        for difficulty in DIFFICULTIES
        if totals[difficulty] > 0
    ]

    if not nonzero:
        return [
            "No solutions documented yet.",
        ]

    lines = [
        "```mermaid",
        "pie showData",
        '    title "Solutions by Difficulty"',
    ]

    for difficulty, count in nonzero:
        lines.append(f'    "{difficulty}" : {count}')

    lines.append("```")

    return lines


def generate_activity_chart(activity_counts):
    days = max(1, int(CONFIG["activity_days"]))
    today = today_local()
    start = today - timedelta(days=days - 1)

    dates = [
        start + timedelta(days=index)
        for index in range(days)
    ]

    labels = [
        f'"{day.strftime("%m-%d")}"'
        for day in dates
    ]

    values = [
        activity_counts.get(day, 0)
        for day in dates
    ]

    maximum = max(1, max(values, default=0))

    return [
        "```mermaid",
        "xychart-beta",
        '    title "Daily Solved Problems"',
        f"    x-axis [{', '.join(labels)}]",
        f'    y-axis "Problems" 0 --> {maximum}',
        f"    bar [{', '.join(map(str, values))}]",
        "```",
    ]


def generate_progress(problems):
    counts = defaultdict(lambda: defaultdict(int))

    for problem in problems:
        counts[problem["topic"]][problem["difficulty"]] += 1

    totals = {
        difficulty: sum(
            counts[topic][difficulty]
            for topic in counts
        )
        for difficulty in DIFFICULTIES
    }

    total = sum(totals.values())

    # Each problem contributes one activity event,
    # using its original solution-upload date.
    activity_counts = defaultdict(int)

    for problem in problems:
        activity_counts[
            date.fromisoformat(problem["date"])
        ] += 1

    activity_dates = set(activity_counts.keys())

    current_streak, longest_streak = calculate_streaks(
        activity_dates
    )

    today = today_local()
    window_start = today - timedelta(
        days=max(1, int(CONFIG["activity_days"])) - 1
    )

    recent_activity = {
        day: count
        for day, count in activity_counts.items()
        if window_start <= day <= today
    }

    active_days = len(activity_dates)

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
        percentage = (
            totals[difficulty] / total * 100
            if total else 0
        )

        lines.append(
            f"| {difficulty} | {totals[difficulty]} "
            f"({percentage:.1f}%) |"
        )

    lines += [
        f"| **Total Solved** | **{total}** |",
        "",
        "## Topic-wise Progress",
        "",
        f"> Initial target: {CONFIG['default_topic_target']} problems per topic. "
        "Individual targets can be configured in `progress_config.json`.",
        "",
        "| Topic | Solved | Target | Completion | Progress |",
        "|---|---:|---:|---:|---|",
    ]

    for topic in TOPICS:
        solved = sum(counts[topic].values())
        target = topic_target(topic)
        percentage = solved / target * 100

        lines.append(
            f"| {topic} | {solved} | {target} "
            f"| {percentage:.1f}% "
            f"| `{progress_bar(percentage)}` |"
        )

    lines += [
        "",
        "## Difficulty Distribution",
        "",
        "| Difficulty | Problems | Distribution |",
        "|---|---:|---:|",
    ]

    for difficulty in DIFFICULTIES:
        percentage = (
            totals[difficulty] / total * 100
            if total else 0
        )

        lines.append(
            f"| {difficulty} | {totals[difficulty]} "
            f"| {percentage:.1f}% |"
        )

    lines += [
        "",
        *generate_difficulty_chart(totals),
        "",
        "## Recently Solved Problems",
        "",
        "| Problem | Topic | Difficulty | Date |",
        "|---|---|---|---|",
    ]

    limit = max(1, int(CONFIG["recent_problems_limit"]))

    for problem in sorted(
        problems,
        key=lambda item: item["date"],
        reverse=True,
    )[:limit]:
        link = f"{problem['path']}/README.md"

        lines.append(
            f"| [{problem['title']}]({link}) "
            f"| {problem['topic']} "
            f"| {problem['difficulty']} "
            f"| {problem['date']} |"
        )

    lines += [
        "",
        "## Streak & Activity",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Current Streak | {current_streak} days |",
        f"| Longest Streak | {longest_streak} days |",
        f"| Total Active Days | {active_days} |",
        f"| Problems in Last {CONFIG['activity_days']} Days "
        f"| {sum(recent_activity.values())} |",
        "",
        f"> Activity is based on the original Git addition date "
        f"of each solution file, using {CONFIG['timezone']}. "
        "Each problem contributes once. Workflow-generated commits "
        "are excluded.",
        "",
        "### Daily Activity",
        "",
        *generate_activity_chart(activity_counts),
        "",
        "---",
        "",
        "_Last generated automatically by GitHub Actions._",
        "",
    ]

    return "\n".join(lines)


if __name__ == "__main__":
    problems = discover_problems()

    PROGRESS_FILE.write_text(
        generate_progress(problems),
        encoding="utf-8",
    )

    print(f"Updated progress.md: {len(problems)} problems")

    for problem in problems:
        print(
            f"- {problem['title']} "
            f"({problem['difficulty']}, {problem['topic']}, "
            f"{problem['date']})"
        )
