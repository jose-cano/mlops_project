# Introduction to Logging

## Why not use `print()`?

During exploration, `print()` statements are often enough:

```python
print("Loading data...")
```

However, production pipelines need more information than a simple message.

A data ingestion job may run automatically overnight without anyone watching it. If something fails, engineers need to know:

- When did the pipeline run?
- Which step was executing?
- Did it fail or complete successfully?
- How many records were processed?
- What went wrong?

Logging provides a structured way to record this information.

Example:

```
2026-07-20 21:13:37 | INFO | Loading data from raw.csv
2026-07-20 21:13:38 | INFO | Removed 17 duplicate rows
2026-07-20 21:13:39 | INFO | Saved curated dataset
```

---

# Configuring the Logger

At the beginning of the script:

```python
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
```

This configures how logging behaves.

## `level=logging.INFO`

Logging has different severity levels:

| Level | Purpose |
|---|---|
| DEBUG | Detailed information useful during development |
| INFO | Normal pipeline events |
| WARNING | Something unexpected happened but execution continues |
| ERROR | A failure occurred |
| CRITICAL | A severe failure that stops the system |

By setting:

```python
level=logging.INFO
```

we are saying:

> "Show INFO messages and anything more serious."

Example:

```python
logger.info("Loaded dataset")
logger.warning("Missing values detected")
logger.error("Database connection failed")
```

---

## `format`

The format controls what each log message looks like:

```python
format="%(asctime)s | %(levelname)s | %(message)s"
```

Each part represents information added automatically.

### `%(asctime)s`

Adds the timestamp.

Example:

```
2026-07-20 21:13:37
```

This allows us to understand when events occurred.

---

### `%(levelname)s`

Adds the severity level.

Example:

```
INFO
WARNING
ERROR
```

This allows engineers to quickly identify important events.

---

### `%(message)s`

Adds the actual message we write.

Example:

```python
logger.info("Loading data")
```

Produces:

```
INFO | Loading data
```

---

# Creating a Logger

After configuring logging:

```python
logger = logging.getLogger(__name__)
```

creates a logger for this specific Python module.

`__name__` is a special Python variable that contains the name of the current file/module.

For example, inside:

```text
src/data.py
```

Python assigns:

```python
__name__ = "__main__"
```

when the file is executed directly:

```bash
python src/data.py
```

However, if another file imports it:

```python
from src import data
```

then:

```python
__name__ = "src.data"
```

This allows Python to identify where log messages originated.

---

# Why not just write `logging.info()`?

You could write:

```python
logging.info("Loading data")
```

and it would work.

However, using:

```python
logger = logging.getLogger(__name__)
```

is preferred because each module gets its own logger.

Imagine the project grows:

```
src/

├── data.py

├── features.py

└── train.py
```

Each file can create:

```python
logger = logging.getLogger(__name__)
```

Then logs can identify their source:

```
INFO | src.data | Loading raw dataset

INFO | src.features | Creating features

INFO | src.train | Training model
```

This becomes extremely useful when debugging larger applications.

---

# Log Files

Currently, our logs only appear in the terminal:

```
INFO | Loading data
INFO | Saving dataset
```

In production systems, logs are often written to files:

```
logs/

└── ingestion.log
```

The pipeline might run automatically every day:

```
Daily ingestion job

↓

Create log file

↓

Process data

↓

Record success/failure
```

If the pipeline fails overnight, an engineer can inspect:

```
ingestion.log
```

to understand what happened.

For example:

```
2026-07-20 02:00:01 | INFO | Starting ingestion
2026-07-20 02:00:03 | INFO | Loaded 91,713 records
2026-07-20 02:00:04 | ERROR | Missing required column: age
```

To save logs to a file, the logger configuration can be extended:

```python
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    filename="logs/ingestion.log"
)
```

Now, instead of only printing messages to the terminal, Python writes the log history to `logs/ingestion.log`.

In larger production systems, these logs are often collected by monitoring platforms rather than stored locally, but the underlying idea is the same: record what happened during each pipeline execution.

---

# Key Lesson

Logging is the production equivalent of leaving breadcrumbs.

During exploration:

```text
Notebook
    |
    print()
    |
    Human watches output
```

In production:

```text
Automated pipeline
    |
    Logging system
    |
    Engineer reviews history
```

Logging allows machine learning systems to operate reliably without requiring a person to watch every execution.