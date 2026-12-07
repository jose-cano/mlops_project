# Phase 01 — Data Ingestion

This branch represents the **first milestone** in the MLOps learning project.

The goal of this phase is **not** to train a machine learning model. Instead, the focus is on building a reproducible **data ingestion pipeline** that transforms raw source data into a clean, validated dataset suitable for downstream machine learning.

A common misconception in many machine learning tutorials is that the workflow begins with a perfectly clean `train.csv`. In production systems, however, machine learning is only one stage of a larger data lifecycle. Before feature engineering or model training can begin, data must first be ingested, validated, and standardized.

This phase focuses exclusively on those data engineering responsibilities.

---

## Objectives

By the end of this phase we will:

- Explore the raw ICU dataset from a data engineering perspective.
- Identify data quality issues.
- Define validation and cleaning rules.
- Implement a reusable ingestion pipeline in Python.
- Produce a curated dataset for downstream machine learning workflows.

No feature engineering or model training occurs in this phase.

---

## Repository Structure

```text
project/
│
├── data/
│   ├── bronze/
│   │   └── raw.csv
|   |   └── WiDS Datathon 2020 Dictionary.csv
│   ├── silver/
|   |   └──icu_data.csv
│   └── gold/
│
├── notebooks/
│   └── 01_eda_ingestion.ipynb
│
├── data_engineering/
│   └── ingest_data.py
│
└── README.md
```

### `data/`

The project follows a simplified **Medallion Architecture**.

- **Bronze** – Raw source data exactly as received.
- **Silver** – Cleaned, validated, and standardized data.
- **Gold** – Business- or domain-specific datasets for downstream consumers.

### `notebooks/`

Contains exploratory notebooks used to understand the dataset and define reusable ingestion rules.

These notebooks document the reasoning behind the ingestion pipeline but are **not** required to execute the project.

### `data_engineering/`

At this stage, `data_engineering/` contains reusable Python code for the data ingestion pipeline.

Unlike notebooks, this code is intended to be automated, tested, and reused.

For this project, the ingestion pipeline reads from a static CSV file to keep the focus on the engineering concepts rather than infrastructure. In a production environment, however, this layer would typically ingest data from operational systems rather than local files. Common examples include:

- Loading newly arrived files from a cloud data lake or object storage.
- Reading from transactional or analytical databases.
- Consuming data from APIs or streaming platforms.
- Executing scheduled ingestion jobs as new data becomes available.

Regardless of the source, the responsibility of the ingestion pipeline is the same: retrieve raw data, validate its quality, apply standardized cleaning rules, and produce a trusted dataset for downstream consumers.

> **Note:** In many organizations, the Medallion Architecture is **not part of the machine learning project itself**. Instead, it is maintained by a data engineering or platform team that ingests and curates data from operational systems. Data scientists and ML engineers typically begin their work by consuming the trusted datasets produced by these pipelines rather than interacting with raw source data directly.
>
> For educational purposes, this project includes a simplified Medallion Architecture so we can demonstrate where machine learning fits within the broader data lifecycle. By implementing both the ingestion pipeline and the ML pipeline ourselves, we gain a more complete understanding of how production ML systems are built end-to-end.

---

## Learning Focus

This phase introduces the distinction between **Data Engineering** and **Machine Learning Engineering**.

The outcome is a trusted dataset—not a trained model.

Later phases will build upon the curated data produced here by adding feature engineering, model training, experiment tracking, deployment, and monitoring.