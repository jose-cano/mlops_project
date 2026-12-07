## Data Engineering vs. Feature Engineering

A common misconception in many machine learning tutorials is that the workflow begins with a perfectly clean `train.csv`. This unintentionally suggests that machine learning starts only after someone has already prepared the data.

In reality, **Data Engineering** and **Feature Engineering** solve different problems.

### Data Engineering

> Make data **trustworthy, consistent, and usable**.

The goal is to produce high-quality datasets that can be consumed by many teams, including analysts, data scientists, and ML engineers.

### Feature Engineering

> Transform trustworthy data into **representations that improve model performance**.

These transformations are model-specific and belong in the ML pipeline rather than the data engineering pipeline.

---

## Example Project Flow

```text
Raw Data (JSON / CSV / API Dump)
        │
        ▼
Data Engineering Pipeline
    • Schema validation
    • Type conversion
    • Deduplication
    • Remove bad records
    • Missing value handling that does not depend on data distribution
    • Standardize categories
    • Join reference data
    • Data quality checks
        │
        ▼
Curated Dataset
        │
        ▼
ML Pipeline
    • Train/Test split
    • Feature engineering
    • Scaling
    • Encoding
    • Imputation
    • Model training
```

> **Notice:** The ML pipeline never consumes the raw data directly. Instead, it uses the curated dataset produced by the Data Engineering pipeline.

---

## Medallion Architecture

A common pattern used by data engineering teams is the **Medallion Architecture**, which organizes data into progressively more refined layers.

### 🥉 Bronze Layer

The Bronze layer stores raw, ingested data exactly as it arrives from source systems.

- Raw CSV files
- API responses
- Database extracts
- Event logs

A data engineering pipeline cleans, validates, and standardizes this data before passing it to the next layer.

---

### 🥈 Silver Layer

The Silver layer contains cleaned, validated, and standardized data that is ready for downstream consumers.

Typical operations include:

- Schema validation
- Type conversion
- Deduplication
- Data quality checks
- Standardized values
- Joining reference data

This is typically the layer consumed by:

- Data analysts
- Data scientists
- ML engineers
- Internal data products

---

### 🥇 Gold Layer

The Gold layer contains business-ready datasets derived from the Silver layer.

Typical outputs include:

- Aggregated metrics
- Reporting tables
- Business KPIs
- Dashboard datasets
- Domain-specific data products

This layer is intended for reporting and analytics rather than raw data exploration.

Examples include:

- Executive dashboards
- Sales reports
- Customer analytics
- Business intelligence tools
- Other downstream data products
