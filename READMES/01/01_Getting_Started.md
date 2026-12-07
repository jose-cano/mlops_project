# Getting Started

Upon opening VS Code, we must initialize a project by creating a folder.

This folder will act as the workspace that houses the project.

We can click the top left and click File > Open Folder > New Folder

When clicking File, this opens up the File Explorer, where we can navigate to where we want our project to live and in the File Explorers top left, we have the option to create a new folder.

Now that we have a folder that acts as a workspace, inside it we can create a virtual environment. This will help isolate the project dependencies and allow us to share the environment.

## Virtual environment

We can use various tools like python venv and UV to manage our virtual environments. Here, I will use python venv.

### Initializing

To create a virtual environment, in VS Code press control backtick ```(Ctrl + `)``` to open a terminal. Ideally, your terminal is a git bash terminal that accepts Linux commands. Now, double check your terminal indicates you are in your projects path (`pwd` command). If not, use the `ls` and `cd` commands to navigate to your project folder.

Next, in the terminal, run the `python -m venv .venv` command to create a `.venv` folder called venv. This is the naming convention for virtual environments.

Confirm a new folder was created called `.venv`. We can now activate this virtual environment with the following commands, depending on your terminal:

- Windows (Git Bash): `source .venv/Scripts/activate` to activate your virtual environment.
    - Path difference. Unlike macOS/Linux (which use bin), Windows creates a `Scripts` folder inside your `.venv` directory, even when using a Unix-style shell like Git Bash.

- macOS / Linux (bash/zsh): `source .venv/bin/activate`
- Windows (PowerShell): `.\.venv\Scripts\Activate.ps1` (Note: If you get a script execution error, run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` first.)
- Windows (Command Prompt): `.venv\Scripts\activate.bat`


### Manage Packages & Exit

- Install packages: Run `python -m pip install <package_name>` while the environment is active.
- Save dependencies: Run `pip freeze > requirements.txt` to export your installed packages.
- Deactivate: Simply run `deactivate` when you are finished working in the environment.

To get started, I will run:
`pip install numpy pandas matplotlib seaborn scipy scikit-learn jupyterlab`
