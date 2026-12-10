import pandas as pd
from sklearn.metrics import f1_score, recall_score, accuracy_score

def calculate_test_scores(model_name, validation_f1, y_true, y_pred):
    """Summarize the model performance of binary classification model.

    Args:
        model_name: str
            Name of the classification model.
        validation_f1: float
            F1 score obtained from cross-validation.
        y_true: array-like
            Binary class labels (0 or 1) of test set target.
        y_pred: array-like
            Binary class labels (0 or 1) of predicted target.

    Returns:
        pd.DataFrame:  A one-row DataFrame containing the model name, 
        validation F1, test F1, test recall, and test accuracy. 
        All scores are rounded to four decimal places.

    Raises:
        ValueError: If model_name is not a non-empty string, 
        validation F1 is not a number between 0 and 1, 
        y_true, y_pred are empty or have different length or 
        contain invalid labels.
    """
    if not isinstance(model_name, str) or not model_name.strip():
        raise ValueError("Expected model_name to be a non-empty string")

    if not isinstance(validation_f1, (int, float)) or not 0 <= validation_f1 <= 1:
        raise ValueError("Validation F1 must be a number between 0 and 1.")

    if len(y_true) == 0 or len(y_pred) == 0:
        raise ValueError("Input labels cannot be empty.")

    if len(y_true) != len(y_pred):
        raise ValueError("True and predicted target labels must have the same length.")

    if not set(y_true).issubset({0, 1}) or not set(y_pred).issubset({0, 1}):
        raise ValueError("Labels must be binary (0 or 1).")


    test_scores = pd.DataFrame(
        [
            {
                "Model": model_name,
                "Validation F1": round(validation_f1, 4),
                "Test F1": round(f1_score(y_true, y_pred, zero_division=0), 4),
                "Test Recall": round(recall_score(y_true, y_pred, zero_division=0s), 4),
                "Test Accuracy": round(accuracy_score(y_true, y_pred), 4),
            }
        ]
    )
    return test_scores