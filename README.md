# Farm Quests — Pixel-Art To-Do List

A cozy, farm-themed task manager where everyday to-dos become little quests. Add tasks, harvest completed ones, earn in-app gold, and enjoy a small animated pixel-art cat wandering around the farm.

The repository contains two versions of the same idea: a browser-based version and a Python terminal version.

## Versions

### Browser version

Built with HTML, CSS, and vanilla JavaScript.

- Add tasks through the form.
- Harvest (remove) tasks when they are complete.
- Earn 10 in-app gold for each harvested task.
- Save tasks and progress in the browser using `localStorage`.
- Show a farm-inspired scene with changing time of day.
- Animate a pixel-art cat, clouds, and a butterfly.
- Respect the browser's reduced-motion preference by slowing animations.

### Terminal version

Implemented in `farm_quests_v2.py` using Python's standard library.

- Add one or multiple quests.
- Track quest growth stages: seed, sprout, and ripe.
- Harvest one or several quests at once.
- Earn gold and progress through farmer titles.
- Display an animated pixel-art cat in supported terminals.
- Save progress in `farm_quests.json`.
- Handle Ctrl+C / end-of-input without losing saved progress.

## Tech stack

- **HTML5**
- **CSS3**
- **JavaScript (Vanilla)**
- **Python 3.7+** for the terminal version
- **localStorage** for browser persistence
- **JSON** for terminal-version save data

## Project structure

```text
Cats-ToDoList/
├── index.html          # Browser app structure
├── style.css           # Pixel-art farm styling and layout
├── script.js           # Tasks, persistence, and animations
├── farm_quests_v2.py   # Terminal version
└── farm_quests.json    # Saved terminal progress
```

## Run the browser version

No build tools or package installation are required.

1. Clone the repository:

   ```bash
   git clone https://github.com/ayanayel/Cats-ToDoList.git
   cd Cats-ToDoList
   ```

2. Open `index.html` in a modern browser.

The browser version stores its data locally in that browser. Clearing site data or using a different browser/device will not automatically transfer the tasks.

## Run the terminal version

Requires Python 3.7 or newer. No third-party packages are needed.

```bash
python farm_quests_v2.py
```

The terminal version creates or updates `farm_quests.json` next to the Python file.

## Design notes

The project uses a playful pixel-art farming metaphor to make task management feel more rewarding. The browser version draws small sprites on canvas and uses CSS/JavaScript animation; the terminal version renders a colored cat using terminal characters and ANSI colors.

## Current limitations

- Browser tasks are stored per browser through `localStorage`; there is no cloud sync or user account.
- The browser and terminal versions use separate storage and do not sync with each other.
- The gold system is a playful reward mechanic and has no real-world value.

## Author

**Aya Hamdoni** · [GitHub](https://github.com/ayanayel)
