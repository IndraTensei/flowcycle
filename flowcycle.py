#!/usr/bin/env python3
"""
FlowCycle — A beautiful terminal Pomodoro timer & focus tracker.

Features:
  - Customizable focus/break intervals
  - Session history with JSON persistence
  - Daily/weekly focus statistics
  - Beautiful TUI with colors and progress bars
  - Optional terminal bell and desktop notifications
  - Export stats to CSV
"""

import argparse
import json
import os
import sys
import time
import signal
import csv
import io
from datetime import datetime, timedelta
from pathlib import Path

try:
    from rich.console import Console
    from rich.progress import Progress, BarColumn, TimeRemainingColumn, TextColumn
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich.align import Align
    from rich import box
    HAS_RICH = True
except ImportError:
    HAS_RICH = False

try:
    import plyer
    HAS_PLYER = True
except ImportError:
    HAS_PLYER = False

# ── Constants ────────────────────────────────────────────────────────────────

APP_NAME = "FlowCycle"
VERSION = "1.0.0"
DEFAULT_FOCUS_MIN = 25
DEFAULT_SHORT_BREAK = 5
DEFAULT_LONG_BREAK = 15
DEFAULT_CYCLES = 4

DATA_DIR = Path.home() / ".flowcycle"
SESSIONS_FILE = DATA_DIR / "sessions.json"

# ── Data persistence ─────────────────────────────────────────────────────────

def load_sessions():
    """Load session history from disk."""
    if SESSIONS_FILE.exists():
        try:
            with open(SESSIONS_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def save_session(session: dict):
    """Append a completed session to disk."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    sessions = load_sessions()
    sessions.append(session)
    with open(SESSIONS_FILE, "w") as f:
        json.dump(sessions, f, indent=2)


# ── Notification helpers ─────────────────────────────────────────────────────

def notify(title: str, message: str):
    """Send a desktop notification (cross-platform)."""
    # Terminal bell
    print("\a", end="", flush=True)

    if HAS_PLYER:
        try:
            from plyer import notification as pn
            pn.notify(title=title, message=message, timeout=5)
        except Exception:
            pass
    else:
        # Fallback: try notify-send on Linux
        if sys.platform == "linux":
            os.system(f'notify-send "{title}" "{message}" 2>/dev/null')


# ── Formatting helpers ───────────────────────────────────────────────────────

def fmt_minutes(mins: float) -> str:
    """Format minutes into human-readable string."""
    total_secs = int(mins * 60)
    h, remainder = divmod(total_secs, 3600)
    m, s = divmod(remainder, 60)
    parts = []
    if h:
        parts.append(f"{h}h")
    if m:
        parts.append(f"{m}m")
    if s and not h:
        parts.append(f"{s}s")
    return " ".join(parts) if parts else "0m"


def progress_bar(pct: float, width: int = 30, fill: str = "█", empty: str = "░") -> str:
    """Simple text progress bar."""
    filled = int(width * pct / 100)
    return fill * filled + empty * (width - filled)


# ── Timer engine ─────────────────────────────────────────────────────────────

def run_timer(minutes: int, label: str, color: str = "cyan", emoji: str = "⏱"):
    """Run a countdown timer with live display."""
    total_seconds = minutes * 60
    start_time = time.time()
    end_time = start_time + total_seconds

    # Handle Ctrl+C gracefully
    interrupted = False

    def handler(sig, frame):
        nonlocal interrupted
        interrupted = True

    old_handler = signal.signal(signal.SIGINT, handler)

    try:
        if HAS_RICH:
            console = Console()
            with Progress(
                TextColumn("[bold]{task.description}"),
                BarColumn(bar_width=40),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TimeRemainingColumn(),
                console=console,
            ) as rich_progress:
                task = rich_progress.add_task(f"{emoji}  {label}", total=total_seconds)
                while not interrupted and time.time() < end_time:
                    elapsed = time.time() - start_time
                    remaining = max(0, end_time - time.time())
                    rich_progress.update(task, completed=elapsed)
                    time.sleep(0.25)
                rich_progress.update(task, completed=total_seconds)
        else:
            # Fallback plain-text timer
            while not interrupted and time.time() < end_time:
                elapsed = time.time() - start_time
                remaining = max(0, end_time - time.time())
                pct = min(100, (elapsed / total_seconds) * 100)
                bar = progress_bar(pct)
                mins_left = int(remaining // 60)
                secs_left = int(remaining % 60)
                sys.stdout.write(
                    f"\r{emoji}  {label}  {bar}  {mins_left:02d}:{secs_left:02d}  "
                )
                sys.stdout.flush()
                time.sleep(0.5)
            sys.stdout.write("\n")
            sys.stdout.flush()
    finally:
        signal.signal(signal.SIGINT, old_handler)

    return not interrupted


# ── Pomodoro session ─────────────────────────────────────────────────────────

def run_pomodoro(args):
    """Run a full Pomodoro session with focus and break cycles."""
    focus_min = args.focus
    short_break = args.short_break
    long_break = args.long_break
    cycles = args.cycles
    tag = args.tag or "general"

    console = Console() if HAS_RICH else None

    if console:
        console.print()
        banner = Panel(
            Align.center(
                f"[bold cyan]🍅 FlowCycle v{VERSION}[/bold cyan]\n"
                f"[dim]Focus: {focus_min}m | Short break: {short_break}m | "
                f"Long break: {long_break}m | Cycles: {cycles}[/dim]"
            ),
            box=box.DOUBLE,
            border_style="cyan",
        )
        console.print(banner)
        console.print()
    else:
        print(f"\n{'='*50}")
        print(f"  🍅 FlowCycle v{VERSION}")
        print(f"  Focus: {focus_min}m | Short break: {short_break}m | Long break: {long_break}m | Cycles: {cycles}")
        print(f"{'='*50}\n")

    completed_cycles = 0
    total_focus_minutes = 0.0
    session_start = datetime.now().isoformat()

    for cycle in range(1, cycles + 1):
        # ── Focus phase ──
        if console:
            console.print(f"[bold green]📚 Cycle {cycle}/{cycles} — Focus Time![/bold green]")
        else:
            print(f"\n📚 Cycle {cycle}/{cycles} — Focus Time!")

        completed = run_timer(focus_min, f"Focus (Cycle {cycle}/{cycles})", emoji="📚")

        if not completed:
            if console:
                console.print("[yellow]⏹  Session interrupted. Saving progress...[/yellow]")
            else:
                print("\n⏹  Session interrupted. Saving progress...")
            break

        completed_cycles += 1
        total_focus_minutes += focus_min

        notify("FlowCycle", f"Focus cycle {cycle}/{cycles} complete! Time for a break.")

        # Save completed focus session
        save_session({
            "type": "focus",
            "cycle": cycle,
            "duration_min": focus_min,
            "tag": tag,
            "timestamp": datetime.now().isoformat(),
            "session_start": session_start,
        })

        # ── Break phase ──
        if cycle < cycles:
            is_long = (cycle % args.long_break_every == 0) if args.long_break_every else False
            break_min = long_break if is_long else short_break
            break_label = "Long Break" if is_long else "Short Break"
            break_emoji = "☕" if is_long else "🌿"

            if console:
                console.print(f"\n[bold blue]{break_emoji} {break_label} — {break_min} minutes[/bold blue]")
            else:
                print(f"\n{break_emoji} {break_label} — {break_min} minutes")

            run_timer(break_min, break_label, emoji=break_emoji)

            notify("FlowCycle", f"{break_label} over! Ready for cycle {cycle + 1}?")

            save_session({
                "type": "break",
                "cycle": cycle,
                "duration_min": break_min,
                "break_type": break_label.lower(),
                "tag": tag,
                "timestamp": datetime.now().isoformat(),
                "session_start": session_start,
            })
        else:
            # Last cycle — no break needed
            pass

    # ── Session summary ──
    session_end = datetime.now().isoformat()

    if console:
        console.print()
        summary = Table(
            title="🍅 Session Complete!",
            box=box.ROUNDED,
            border_style="green",
            show_header=False,
        )
        summary.add_column("Metric", style="bold")
        summary.add_column("Value", style="cyan")
        summary.add_row("Completed Cycles", f"{completed_cycles}/{cycles}")
        summary.add_row("Total Focus Time", fmt_minutes(total_focus_minutes))
        summary.add_row("Tag", tag)
        console.print(summary)
        console.print()
    else:
        print(f"\n{'='*40}")
        print(f"  🍅 Session Complete!")
        print(f"  Completed Cycles: {completed_cycles}/{cycles}")
        print(f"  Total Focus Time: {fmt_minutes(total_focus_minutes)}")
        print(f"  Tag: {tag}")
        print(f"{'='*40}\n")


# ── Stats command ────────────────────────────────────────────────────────────

def show_stats(args):
    """Display focus statistics."""
    sessions = load_sessions()
    console = Console() if HAS_RICH else None

    if not sessions:
        if console:
            console.print("[yellow]No sessions recorded yet. Start your first Pomodoro![/yellow]")
        else:
            print("No sessions recorded yet. Start your first Pomodoro!")
        return

    # Filter by time range
    now = datetime.now()
    if args.days:
        cutoff = (now - timedelta(days=args.days)).isoformat()
        sessions = [s for s in sessions if s.get("timestamp", "") >= cutoff]

    focus_sessions = [s for s in sessions if s.get("type") == "focus"]
    break_sessions = [s for s in sessions if s.get("type") == "break"]

    total_focus = sum(s.get("duration_min", 0) for s in focus_sessions)
    total_break = sum(s.get("duration_min", 0) for s in break_sessions)
    total_sessions = len(focus_sessions)

    if console:
        console.print()
        title = f"📊 FlowCycle Stats (last {args.days} days)" if args.days else "📊 FlowCycle Stats (All Time)"
        table = Table(title=title, box=box.ROUNDED, border_style="blue")
        table.add_column("Metric", style="bold")
        table.add_column("Value", style="cyan", justify="right")
        table.add_row("Total Focus Sessions", str(total_sessions))
        table.add_row("Total Focus Time", fmt_minutes(total_focus))
        table.add_row("Total Break Time", fmt_minutes(total_break))
        table.add_row("Avg per Session", fmt_minutes(total_focus / total_sessions) if total_sessions else "0m")

        # Tag breakdown
        tags = {}
        for s in focus_sessions:
            t = s.get("tag", "general")
            tags[t] = tags.get(t, 0) + s.get("duration_min", 0)
        if tags:
            table.add_row("", "")
            table.add_row("[bold]By Tag[/bold]", "")
            for tag, mins in sorted(tags.items(), key=lambda x: -x[1]):
                table.add_row(f"  {tag}", fmt_minutes(mins))

        console.print(table)
        console.print()
    else:
        label = f"(last {args.days} days)" if args.days else "(All Time)"
        print(f"\n📊 FlowCycle Stats {label}")
        print(f"  Total Focus Sessions: {total_sessions}")
        print(f"  Total Focus Time: {fmt_minutes(total_focus)}")
        print(f"  Total Break Time: {fmt_minutes(total_break)}")
        print(f"  Avg per Session: {fmt_minutes(total_focus / total_sessions) if total_sessions else '0m'}")
        tags = {}
        for s in focus_sessions:
            t = s.get("tag", "general")
            tags[t] = tags.get(t, 0) + s.get("duration_min", 0)
        if tags:
            print(f"\n  By Tag:")
            for tag, mins in sorted(tags.items(), key=lambda x: -x[1]):
                print(f"    {tag}: {fmt_minutes(mins)}")
        print()


# ── Export command ───────────────────────────────────────────────────────────

def export_csv(args):
    """Export session data to CSV."""
    sessions = load_sessions()
    output_path = args.output or "flowcycle-export.csv"

    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "type", "cycle", "duration_min", "tag", "break_type"])
        writer.writeheader()
        for s in sessions:
            writer.writerow({
                "timestamp": s.get("timestamp", ""),
                "type": s.get("type", ""),
                "cycle": s.get("cycle", ""),
                "duration_min": s.get("duration_min", ""),
                "tag": s.get("tag", ""),
                "break_type": s.get("break_type", ""),
            })

    print(f"✅ Exported {len(sessions)} sessions to {output_path}")


# ── History command ──────────────────────────────────────────────────────────

def show_history(args):
    """Show recent session history."""
    sessions = load_sessions()
    console = Console() if HAS_RICH else None

    if not sessions:
        print("No sessions recorded yet.")
        return

    recent = sessions[-args.limit:]

    if console:
        table = Table(title="📜 Recent Sessions", box=box.SIMPLE_HEAVY)
        table.add_column("Time", style="dim")
        table.add_column("Type", style="bold")
        table.add_column("Cycle", justify="center")
        table.add_column("Duration", justify="right")
        table.add_column("Tag", style="cyan")
        for s in recent:
            ts = s.get("timestamp", "")[:16].replace("T", " ")
            stype = s.get("type", "?")
            emoji = "📚" if stype == "focus" else "🌿"
            table.add_row(
                ts,
                f"{emoji} {stype}",
                str(s.get("cycle", "-")),
                f"{s.get('duration_min', 0)}m",
                s.get("tag", "general"),
            )
        console.print(table)
    else:
        print("\n📜 Recent Sessions")
        print(f"  {'Time':<16} {'Type':<10} {'Cycle':<7} {'Duration':<10} Tag")
        print(f"  {'-'*55}")
        for s in recent:
            ts = s.get("timestamp", "")[:16].replace("T", " ")
            print(f"  {ts:<16} {s.get('type','?'):<10} {str(s.get('cycle','-')):<7} {s.get('duration_min',0)}m{'':>6} {s.get('tag','general')}")
        print()


# ── Main CLI ─────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="flowcycle",
        description="🍅 FlowCycle — A beautiful terminal Pomodoro timer & focus tracker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Examples:
  flowcycle start                     # Start a default Pomodoro session (25/5/15, 4 cycles)
  flowcycle start -f 50 -s 10         # 50min focus, 10min short breaks
  flowcycle start -t coding           # Tag session as "coding"
  flowcycle stats                     # View all-time stats
  flowcycle stats --days 7            # View last 7 days
  flowcycle history                   # Show recent sessions
  flowcycle export -o my-data.csv     # Export to CSV
""",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # start
    start_p = subparsers.add_parser("start", help="Start a Pomodoro session")
    start_p.add_argument("-f", "--focus", type=int, default=DEFAULT_FOCUS_MIN,
                         help=f"Focus duration in minutes (default: {DEFAULT_FOCUS_MIN})")
    start_p.add_argument("-s", "--short-break", type=int, default=DEFAULT_SHORT_BREAK,
                         help=f"Short break duration in minutes (default: {DEFAULT_SHORT_BREAK})")
    start_p.add_argument("-l", "--long-break", type=int, default=DEFAULT_LONG_BREAK,
                         help=f"Long break duration in minutes (default: {DEFAULT_LONG_BREAK})")
    start_p.add_argument("-c", "--cycles", type=int, default=DEFAULT_CYCLES,
                         help=f"Number of cycles (default: {DEFAULT_CYCLES})")
    start_p.add_argument("-t", "--tag", type=str, default="general",
                         help="Tag for this session (e.g., coding, writing, studying)")
    start_p.add_argument("--long-break-every", type=int, default=0,
                         help="Take a long break every N cycles (default: off)")

    # stats
    stats_p = subparsers.add_parser("stats", help="View focus statistics")
    stats_p.add_argument("--days", type=int, default=0,
                         help="Show stats for the last N days (default: all time)")

    # history
    hist_p = subparsers.add_parser("history", help="Show recent session history")
    hist_p.add_argument("-n", "--limit", type=int, default=20,
                        help="Number of sessions to show (default: 20)")

    # export
    export_p = subparsers.add_parser("export", help="Export session data to CSV")
    export_p.add_argument("-o", "--output", type=str, default="flowcycle-export.csv",
                          help="Output CSV file path (default: flowcycle-export.csv)")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "start":
        run_pomodoro(args)
    elif args.command == "stats":
        show_stats(args)
    elif args.command == "history":
        show_history(args)
    elif args.command == "export":
        export_csv(args)


if __name__ == "__main__":
    main()
