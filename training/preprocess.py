"""
preprocess.py

Reusable preprocessing pipelines for machine learning models.
"""

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


def build_categorical_pipeline():
    return Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            (
                "encoder",
                OneHotEncoder(handle_unknown="ignore"),
            ),
        ]
    )


def build_numerical_pipeline():
    return Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
        ]
    )


def build_preprocessor(
    categorical_columns,
    numerical_columns,
):
    return ColumnTransformer(
        transformers=[
            (
                "categorical",
                build_categorical_pipeline(),
                categorical_columns,
            ),
            (
                "numerical",
                build_numerical_pipeline(),
                numerical_columns,
            ),
        ]
    )