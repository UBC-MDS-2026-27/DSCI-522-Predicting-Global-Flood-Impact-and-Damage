"""Train, compare, tune, and evaluate flood fatality classification models.

Reads preprocessed training and test CSV datasets, compares a Dummy baseline,
Logistic Regression, and Decision Tree with stratified 5-fold cross-validation,
tunes the Decision Tree with RandomizedSearchCV, evaluates once on the test
set, and writes summary CSV tables and a confusion matrix PNG to results_dir.
"""

import os

import click
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    confusion_matrix,
    f1_score,
    recall_score,
)
from sklearn.model_selection import (
    RandomizedSearchCV,
    StratifiedKFold,
    cross_validate,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

NUMERIC_FEATURES = ["Year", "Lat", "Lon", "Affected", "Injured"]
CATEGORICAL_FEATURES = ["Country"]
TARGET_COL = "Fatal"


def build_preprocessor():
    """Build the ColumnTransformer for numeric and categorical features."""
    return make_column_transformer(
        (
            make_pipeline(SimpleImputer(strategy="median"), StandardScaler()),
            NUMERIC_FEATURES,
        ),
        (
            make_pipeline(
                SimpleImputer(strategy="most_frequent"),
                OneHotEncoder(handle_unknown="ignore"),
            ),
            CATEGORICAL_FEATURES,
        ),
    )


@click.command()
@click.option(
    "--train-data",
    required=True,
    type=click.Path(exists=True, dir_okay=False),
    help="Path to the preprocessed training CSV file.",
)
@click.option(
    "--test-data",
    required=True,
    type=click.Path(exists=True, dir_okay=False),
    help="Path to the preprocessed test CSV file.",
)
@click.option(
    "--results-dir",
    required=True,
    type=click.Path(file_okay=False),
    help="Directory where output CSV tables and PNG figures will be saved.",
)
@click.option(
    "--seed",
    default=522,
    show_default=True,
    type=int,
    help="Random seed for cross-validation, models, and hyperparameter search.",
)
def main(train_data, test_data, results_dir, seed):
    """Run model selection, hyperparameter tuning, and final test evaluation."""
    os.makedirs(results_dir, exist_ok=True)

    train_df = pd.read_csv(train_data)
    test_df = pd.read_csv(test_data)

    feature_cols = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    X_train, y_train = train_df[feature_cols], train_df[TARGET_COL]
    X_test, y_test = test_df[feature_cols], test_df[TARGET_COL]

    preprocessor = build_preprocessor()
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    scoring = ["f1", "recall"]

    models = {
        "Dummy": make_pipeline(
            preprocessor, DummyClassifier(strategy="most_frequent")
        ),
        "Logistic Regression": make_pipeline(
            preprocessor,
            LogisticRegression(
                max_iter=1000, class_weight="balanced", random_state=seed
            ),
        ),
        "Decision Tree": make_pipeline(
            preprocessor,
            DecisionTreeClassifier(
                max_depth=15, class_weight="balanced", random_state=seed
            ),
        ),
    }

    results = {}
    for name, pipe in models.items():
        scores = cross_validate(pipe, X_train, y_train, cv=cv, scoring=scoring)
        results[name] = {m: scores[f"test_{m}"].mean() for m in scoring}

    cv_results = (
        pd.DataFrame(results)
        .T.sort_values("f1", ascending=False)
        .round(4)
        .reset_index()
        .rename(columns={"index": "Model", "f1": "F1", "recall": "Recall"})
    )
    cv_results.to_csv(os.path.join(results_dir, "cv_results.csv"), index=False)

    dt_pipe = make_pipeline(
        preprocessor,
        DecisionTreeClassifier(class_weight="balanced", random_state=seed),
    )
    param_dist = {
        "decisiontreeclassifier__max_depth": [5, 10, 15, 20, 30, None],
        "decisiontreeclassifier__min_samples_leaf": [1, 5, 10, 20],
    }

    search = RandomizedSearchCV(
        dt_pipe, param_dist, n_iter=10, cv=5, scoring="f1", random_state=seed
    )
    search.fit(X_train, y_train)
    best_model = search.best_estimator_

    best_params_df = pd.DataFrame(
        [
            {
                "max_depth": search.best_params_[
                    "decisiontreeclassifier__max_depth"
                ],
                "min_samples_leaf": search.best_params_[
                    "decisiontreeclassifier__min_samples_leaf"
                ],
                "Validation F1": round(search.best_score_, 4),
            }
        ]
    )
    best_params_df.to_csv(
        os.path.join(results_dir, "best_params.csv"), index=False
    )

    y_pred = best_model.predict(X_test)
    test_scores = pd.DataFrame(
        [
            {
                "Model": "Decision Tree",
                "Validation F1": round(search.best_score_, 4),
                "Test F1": round(f1_score(y_test, y_pred), 4),
                "Test Recall": round(recall_score(y_test, y_pred), 4),
                "Test Accuracy": round(best_model.score(X_test, y_test), 4),
            }
        ]
    )
    test_scores.to_csv(
        os.path.join(results_dir, "test_scores.csv"), index=False
    )

    cm = confusion_matrix(y_test, y_pred)
    cm_df = pd.DataFrame(
        cm,
        index=["Actual Non-Fatal", "Actual Fatal"],
        columns=["Pred Non-Fatal", "Pred Fatal"],
    )
    cm_df.to_csv(os.path.join(results_dir, "confusion_matrix.csv"))

    fig, ax = plt.subplots(figsize=(6, 5))
    disp = ConfusionMatrixDisplay(
        confusion_matrix=cm, display_labels=["Non-Fatal", "Fatal"]
    )
    disp.plot(cmap="Blues", values_format=",d", ax=ax)
    ax.grid(False)
    ax.set_title("Decision Tree Confusion Matrix (Test Set)")
    plt.tight_layout()
    fig.savefig(os.path.join(results_dir, "confusion_matrix.png"), dpi=300)
    plt.close(fig)

    click.echo(f"Saved modelling outputs to {results_dir}/")


if __name__ == "__main__":
    main()