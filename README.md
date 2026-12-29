# breakout

A single-player Breakout game for macOS, written in Python with the standard-library Tkinter interface. It has arrow-key paddle control, ball physics, bricks, score, lives, levels, and no sound.

## Run on your Mac

1. Install Python 3.10 or newer if you do not already have it. The [Python.org macOS installer](https://www.python.org/downloads/macos/) includes Tkinter.
2. Open Terminal in this project folder.
3. Run:

   ```bash
   python3 breakout.py
   ```

If your Homebrew Python installation cannot import Tkinter, install the package matching your Python version. For example, with Python 3.15:

```bash
brew install python-tk@3.15
```

Then run `python3 breakout.py` again.

## Controls

- **Left and Right arrow keys:** move the paddle.
- **Space:** launch the ball, or start the next level after clearing the bricks.
- **P:** pause or resume.
- **R:** restart the game.
- **Esc:** quit.

## Game rules

- You have three lives. Let the ball fall past the bottom of the screen to lose a life.
- Each brick is worth 10 points.
- Clear all the bricks to advance to the next level. The ball becomes faster in later levels.
- The game ends when you lose all three lives. Press **R** to play again.

## Tests

Run the standard-library test suite from the project folder:

```bash
python3 -m unittest discover -s tests -v
```
