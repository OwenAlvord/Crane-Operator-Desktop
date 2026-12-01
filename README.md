# Crane Operator Desktop Simulator

A beginner-friendly Tkinter crane game. Use the keyboard to pick up loads and deliver each one to its matching target. This is a simplified game, not real-world crane training or safety guidance.

## Requirements

- Windows
- Python 3 with Tkinter (Tkinter is included with the standard Windows installer for Python)

The application uses only Python's standard library; no extra packages are needed.

## Installation

1. Install Python 3 from [python.org](https://www.python.org/downloads/). During setup, keep the Tcl/Tk and IDLE option enabled and select **Add python.exe to PATH** if offered.
2. Open Command Prompt or a terminal in the project folder.
3. Check that Python is available:

   ```text
   python --version
   ```

If Windows does not recognize `python`, try `py --version` and use `py` in place of `python` in the commands below.

## Run the application

From the project folder, run:

```text
python app.py
```

Choose a wind strength before starting. Use Left and Right arrow keys to move the hook one foot at a time; press Space to pick up or deliver a load. Use Reset to start a new round.

## Run the logic tests

From the project folder:

```text
python -m unittest discover -s tests -p test_app_logic.py -v
```

The logic tests check chart lookup, capacity boundaries, delivery scoring and limits, and wind displacement. GUI interaction should also be checked by launching the application and playing a round.
