# Python Logging Guide

## Purpose

This document outlines how to configure Python logging so that application messages are both:

- Saved to a persistent log file.
- Displayed in the terminal during execution.

This setup is intended for use across our machine learning training, evaluation, and prediction scripts.

---

## 1. Why Use Python Logging?

Logging provides visibility into application execution without relying entirely on `print()` statements.

It is particularly useful for machine learning workflows because it allows us to:

- Track training progress.
- Record model performance and evaluation metrics.
- Identify errors and warnings.
- Maintain a history of model runs.
- Debug issues after a script has finished executing.

Unlike `print()`, logging supports severity levels, timestamps, and configurable output destinations.

---

## 2. Recommended Logging Configuration

We recommend using both a `FileHandler` and a `StreamHandler`.

```python
import logging
from pathlib import Path

# Define log directory
BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, mode="a"),
        logging.StreamHandler(),
    ],
    force=True,
)

# Create module-level logger
logger = logging.getLogger(__name__)
logger.info("Logging initialized.")
```

### What each component does

| Component | Purpose |
| :--- | :--- |
| `LOG_DIR.mkdir()` | Creates the log directory if it doesn't exist. |
| `FileHandler()` | Writes log messages to a file. |
| `StreamHandler()` | Displays log messages in the terminal (`stderr` by default). |
| `level=logging.INFO` | Sets the minimum logging severity. |
| `format` | Defines the structure of each log message. |
| `force=True` | Replaces existing root logger handlers and applies this configuration. |
| `getLogger(__name__)` | Creates a logger associated with the current module. |

---

## 3. Understanding Logging Levels

Python provides five commonly used logging levels:

| Level | Value | Intended use |
| :--- | :--- | :--- |
| `DEBUG` | 10 | Detailed debugging information. |
| `INFO` | 20 | General application progress. |
| `WARNING` | 30 | Unexpected situations that don't stop execution. |
| `ERROR` | 40 | Errors that prevent an operation from completing. |
| `CRITICAL` | 50 | Severe errors that may prevent the application from continuing. |

Example:

```python
logger.debug("Loading training configuration.")
logger.info("Starting model training.")
logger.warning("Missing values detected.")
logger.error("Model evaluation failed.")
logger.critical("Unable to load required dataset.")
```

With `level=logging.INFO`, `DEBUG` messages are excluded, while `INFO` and higher-severity messages are recorded.

---

## 4. Why Was Logging Only Saving to a File?

Initially, our logging configuration looked like this:

```python
logging.basicConfig(
    filename=LOG_FILE,
    filemode="a",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    force=True,
)
```

The problem was that specifying `filename` creates a `FileHandler`, but does not automatically create a terminal output handler. As a result, messages were saved to the log file but weren't displayed in the terminal.

### Solution

Add a `StreamHandler`:

```python
handlers=[
    logging.FileHandler(LOG_FILE, mode="a"),
    logging.StreamHandler(),
]
```

This allows messages to be sent to both destinations simultaneously.

---

## 5. Understanding `force=True`

Another important consideration is Python's `logging.basicConfig()` behavior.

By default, `basicConfig()` does nothing if the root logger already has handlers configured. This can happen when:

- Another imported module configures logging.
- A notebook or IDE initializes logging.
- Another part of the application creates a logging handler.

Using:

```python
force=True
```

forces Python to remove existing root handlers and apply the new configuration.

> **Important:** Only configure the root logger once during application startup. Avoid repeatedly using `force=True` in individual modules because it can remove handlers configured elsewhere.

---

## 6. Recommended Project Structure

For larger projects, keep logging configuration separate from application logic.

Example:

```text
project/
│
├── config.py
├── logging_config.py
├── training.py
├── evaluation.py
├── prediction.py
├── utils.py
│
├── logs/
│   └── app.log
│
└── models/
```

### `logging_config.py`

```python
import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, mode="a"),
            logging.StreamHandler(),
        ],
        force=True,
    )
```

### `training.py`

```python
import logging
from logging_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)


def main():
    logger.info("Starting model training.")
    # Training logic goes here
    logger.info("Model training completed.")


if __name__ == "__main__":
    main()
```

Other modules can obtain their own named loggers:

```python
import logging

logger = logging.getLogger(__name__)
```

They will inherit the root logger's handlers without needing to configure logging again.

---

## 7. Example Output

Terminal output:

```text
2026-12-28 17:30:01 | INFO | training | Logging initialized.
2026-12-28 17:30:02 | INFO | training | Starting model training.
2026-12-28 17:30:05 | INFO | training | Starting RandomizedSearchCV...
2026-12-28 17:35:42 | INFO | training | Best CV ROC-AUC: 0.8421
2026-12-28 17:35:43 | INFO | training | Model training completed.
```

The same messages are saved to:

```text
project/logs/app.log
```

---

## 8. Important Considerations

### Relative vs. Absolute Paths

Avoid relying on relative paths such as:

```python
filename="logs/app.log"
```

Relative paths depend on the current working directory. Using:

```python
BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "logs" / "app.log"
```

makes the log location predictable relative to the Python file.

### Logging vs. Print Statements

Use logging for application events:

```python
logger.info("Model training started.")
logger.info("Evaluation completed.")
```

Use `print()` when displaying interactive or user-facing output, such as a formatted metrics summary.

### Scikit-learn Verbosity

Some libraries, including scikit-learn's `RandomizedSearchCV`, print progress directly to `stdout`. For example:

```python
RandomizedSearchCV(
    estimator=pipeline,
    n_iter=3,
    cv=3,
    verbose=1,
)
```

These progress messages are not automatically captured by Python's logging system.

### Log File Growth

Using `mode="a"` appends new messages to the existing file. For long-running projects, consider using `RotatingFileHandler` to prevent log files from growing indefinitely.

---

## 9. Troubleshooting Checklist

If logging isn't behaving as expected, check the following:

- Does the log directory exist?
- Is `LOG_FILE` pointing to the expected location?
- Is `logging.basicConfig()` being called?
- Is `force=True` needed because another module configured logging?
- Is a `FileHandler` configured?
- Is a `StreamHandler` configured?
- Is the logging level set appropriately?
- Are messages being sent through `logger.info()` rather than another logger?
- Is logging being reconfigured elsewhere in the application?

A quick diagnostic:

```python
print("Log file:", LOG_FILE.resolve())
print("Root handlers:", logging.getLogger().handlers)
logger.info("Testing INFO logging.")
logger.warning("Testing WARNING logging.")
logger.error("Testing ERROR logging.")
```

---

## 10. Team Recommendations

For consistency across our machine learning projects:

1. Use a centralized logging configuration.
2. Use named loggers with `logging.getLogger(__name__)`.
3. Log important milestones throughout training and evaluation.
4. Record model parameters and evaluation metrics.
5. Include timestamps and severity levels in log messages.
6. Avoid excessive `print()` statements for application tracking.
7. Use absolute paths for log storage.
8. Consider log rotation for production workflows.
9. Never log passwords, API keys, credentials, or sensitive dataset information.

> **Bottom line:** Configure logging once at application startup, use both `FileHandler` and `StreamHandler`, and let individual modules inherit the configuration. This provides consistent terminal visibility and persistent logging across the project.