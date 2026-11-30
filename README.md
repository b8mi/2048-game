
# Pocket 2048

> A minimalist clone of the 2048 number-merging puzzle in pure Tkinter.

A tiny, standalone Python desktop project. **Only three repository files**: `main.py`, `README.md`, and `requirements.txt`.

## Features

* Authentic tile sliding and merging
* Live score and game-over detection
* Random 2 and 4 spawning
* Keep playing after reaching 2048
* R keyboard shortcut to restart the game
* Confirmation dialog to prevent accidental resets
* New Game button
* Minimalist desktop interface

## Requirements

* Python **3.10+**
* Tkinter (usually included with Python on Windows)

No third-party packages required. Tkinter ships with most Python installations (including Windows Python).

## Run

```bash
python main.py
```

On Windows, `py main.py` also works when the Python launcher is installed.

## How to use

Press the **arrow keys** to slide the number tiles. Matching numbers merge when they collide.

Combine tiles to reach 2048, or keep playing to achieve a higher score.

Press **R** or click **NEW GAME** to restart at any time.

A confirmation dialog will appear before restarting to prevent accidental loss of progress. Select **Yes** to start a new game or **No** to continue playing.

## Controls

| Key | Action |
| --- | --- |
| Up Arrow | Move tiles up |
| Down Arrow | Move tiles down |
| Left Arrow | Move tiles left |
| Right Arrow | Move tiles right |
| R | Open restart confirmation |

Confirming a restart clears the board, resets the score and spawns two new tiles. Cancelling preserves your current progress.
