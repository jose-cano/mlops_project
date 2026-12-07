# Moving from Notebooks to Production Code

## Why did we move this code out of a notebook?

During exploration, notebooks are extremely useful. They allow us to quickly:

- Load data.
- Inspect columns.
- Visualize distributions.
- Test ideas.
- Experiment with transformations.

However, notebooks are designed for **exploration**, not for running repeatable production workflows.

A notebook might contain the steps:

```text
Load CSV

↓

Remove duplicates

↓

Fix data issues

↓

Save cleaned dataset
```

but the execution history matters. Someone may run cells out of order, forget to run a cleaning step, or modify a cell without documenting the change.

A production data pipeline needs to be:

- Repeatable.
- Automated.
- Testable.
- Version controlled.
- Executable without human intervention.

Therefore, the exploratory notebook was refactored into a Python script.

The notebook answers:

> "What should we do?"

The script answers:

> "How do we reliably do it every time?"

---

# Why did we split the code into functions?

A common beginner pattern is to write a long script:

```python
load data

remove duplicates

fix columns

save file
```

This works, but as projects grow it becomes difficult to understand, modify, and test.

Instead, we split the pipeline into small functions:

```text
load_data()

↓

remove_duplicates()

↓

correct_min_max_pairs()

↓

standardize_strings()

↓

save_data()
```

Each function has one responsibility.

This provides several benefits:

## Readability

The pipeline becomes easy to understand:

```python
df = load_data()

df = remove_duplicates(df)

df = correct_min_max_pairs(df)

save_data(df)
```

The high-level workflow is immediately visible.

---

## Reusability

A function can be used in multiple places.

For example, if another pipeline needs the same duplicate removal logic, we can reuse:

```python
remove_duplicates()
```

instead of copying and pasting code.

---

## Testing

Small functions are easier to test.

For example:

```python
correct_min_max_pairs()
```

can be tested with a small example dataset without needing to run the entire ingestion pipeline.

---

# Why do we use `if __name__ == "__main__"`?

At the bottom of the script:

```python
if __name__ == "__main__":
    main()
```

This tells Python:

> "Only run the pipeline when this file is executed directly."

For example:

```bash
uv run src/data.py
```

will execute:

```python
main()
```

However, if another file imports this module:

```python
from src.data import load_data
```

the pipeline will not automatically run.

This distinction becomes important as projects grow.

A module should be reusable without causing unexpected side effects.

---

# Why add logging?

During exploration, we often use:

```python
print()
```

Example:

```python
print("Loading data...")
```

This works for small scripts, but production pipelines need more context.

Logging provides:

- Timestamps.
- Severity levels.
- Consistent messages.
- Better debugging information.

Example:

```text
2026-07-20 21:13:37 | INFO | Loading data from raw.csv

2026-07-20 21:13:38 | INFO | Removed 17 duplicate rows

2026-07-20 21:13:39 | INFO | Saved curated dataset
```

Later, these logs can be sent to monitoring systems so engineers can understand what happened during automated jobs.

---

# Why are paths handled differently?

Originally, the script used:

```python
Path("../data/bronze/raw.csv")
```

This works only if the script is executed from a specific directory.

For example:

```text
Project/

├── data/

│   └── bronze/raw.csv

└── src/

    └── data.py
```

If we run:

```bash
cd src

python data.py
```

then:

```python
../data/bronze/raw.csv
```

works.

However, if we run from the project root:

```bash
python src/data.py
```

Python interprets the path relative to the current working directory, not the script location.

The path may point somewhere completely different.

---

## The solution

We create the project root dynamically:

```python
PROJECT_ROOT = Path(__file__).resolve().parent.parent
```

This finds the location of the project regardless of where the command is executed.

Then:

```python
BRONZE_PATH = PROJECT_ROOT / "data" / "bronze" / "raw.csv"
```

always points to:

```text
Project/data/bronze/raw.csv
```

This makes the pipeline more reliable when run from:

- VS Code.
- The command line.
- Automated jobs.
- CI/CD pipelines.
- Cloud environments.

---

# Key Lesson

The goal of this refactor was not simply to make the code "cleaner."

The goal was to transform exploratory analysis into a **reproducible data pipeline**.

We moved from:

```text
Notebook

↓

Human manually runs steps

↓

Clean dataset
```

to:

```text
Python pipeline

↓

Automated execution

↓

Validated dataset
```

This transition is one of the first steps from data science experimentation toward production machine learning engineering.