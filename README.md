# FlowCycle — A beautiful terminal Pomodoro timer & focus tracker

<p align="center">
  <br/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License">
  <img src="https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey?style=flat-square" alt="Platform">
  <br/>
  <b>Stay focused. Track progress. Crush your goals.</b>
</p>

---

FlowCycle is a beautiful, full-featured **Pomodoro timer** that lives right in your terminal. No browser tabs. No distracting apps. Just you, your terminal, and a plan.

It tracks every focus session, lets you tag your work, shows detailed statistics, and exports your data to CSV — all from the command line.

## ✨ Features

- **🍅 Classic Pomodoro** — customizable focus, short break, and long break intervals
- **📊 Session tracking** — every session is saved to a local JSON file for later analysis
- **📈 Statistics** — view total focus time, averages, and breakdowns by tag
- **📜 History** — browse your recent sessions in a clean table
- **📁 CSV export** — export all your data for spreadsheets or further analysis
- **🏷 Tags** — tag sessions as coding, writing, studying, etc.
- **🔔 Notifications** — terminal bell + cross-platform desktop notifications (via `plyer`)
- **🎨 Beautiful TUI** — colored progress bars, tables, and panels via `Rich` (gracefully degrades without it)
- **⌨️ Keyboard interrupt handling** — Ctrl+C saves your progress instead of crashing
- **Cross-platform** — works on Linux, macOS, and Windows

## 🚀 Installation

### From source

```bash
git clone https://github.com/IndraTensei/flowcycle.git
cd flowcycle
pip install -e .
```

### Dependencies

- Python 3.8+
- `rich` (auto-installed) — for the beautiful terminal UI
- `plyer` (optional) — for desktop notifications

```bash
# Optional: for desktop notifications
pip install plyer
```

## 📖 Usage

### Start a Pomodoro session

```bash
# Default: 25min focus, 5min short break, 15min long break, 4 cycles
flowcycle start

# Custom intervals
flowcycle start --focus 50 --short-break 10 --long-break 20 --cycles 6

# Quick shorthand
flowcycle start -f 50 -s 10 -l 20 -c 6

# Tag your session
flowcycle start -t coding
flowcycle start -t "deep writing"
```

### View statistics

```bash
# All-time stats
flowcycle stats

# Last 7 days
flowcycle stats --days 7

# Last 30 days
flowcycle stats --days 30
```

### View session history

```bash
# Last 20 sessions (default)
flowcycle history

# Last 50 sessions
flowcycle history -n 50
```

### Export to CSV

```bash
flowcycle export
flowcycle export -o my-focus-data.csv
```

### Combine with a tag for daily workflows

```bash
# Morning coding session
flowcycle start -f 25 -t coding -c 4

# Afternoon writing session  
flowcycle start -f 50 -t writing -c 2

# Check how productive you were
flowcycle stats --days 1
```

## 🎛 Configuration

Session data is stored in `~/.flowcycle/sessions.json`. You can back this up, version-control it, or move it between machines.

## 🗂 Project Structure

```
flowcycle/
├── flowcycle.py        # Main CLI application (single file)
├── pyproject.toml      # Package metadata & dependencies
├── README.md           # This file
├── .gitignore          # Git ignore rules
└── LICENSE             # MIT License
```

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

Ideas for contributions:
- [ ] Sound effects (ambient rain, café sounds)
- [ ] TOML/YAML config file for default intervals
- [ ] Streak tracking (consecutive days of hitting focus goals)
- [ ] Weekly email reports
- [ ] Integration with task managers (Todoist, Linear, etc.)

## 📝 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

Made with 🍅 by IndraTensei
