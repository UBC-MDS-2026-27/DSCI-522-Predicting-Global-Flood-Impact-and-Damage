import pandas as pd
import pytest

from src.calculate_test_scores import calculate_test_scores


# Normal Case 1:all predictions correct
def test_perfect_case():
    result = calculate_test_scores(
        model_name="Decision Tree",
        validation_f1=0.9,
        y_true=[0, 1, 0, 1],
        y_pred=[0, 1, 0, 1],
    )

    assert result.loc[0, "Model"] == "Decision Tree"
    assert result.loc[0, "Validation F1"] == pytest.approx(0.9)
    assert result.loc[0, "Test F1"] == pytest.approx(1.0)
    assert result.loc[0, "Test Recall"] == pytest.approx(1.0)
    assert result.loc[0, "Test Accuracy"] == pytest.approx(1.0)


# Normal Case 2:partail predictions correct
def test_partial_correct():
    result = calculate_test_scores(
        model_name="Logistic Regression",
        validation_f1=0.654321,
        y_true=[0, 0, 1, 1],
        y_pred=[0, 1, 1, 1],
    )

    assert result.loc[0, "Model"] == "Logistic Regression"
    assert result.loc[0, "Validation F1"] == pytest.approx(0.6543)
    assert result.loc[0, "Test F1"] == pytest.approx(0.8)
    assert result.loc[0, "Test Recall"] == pytest.approx(1.0)
    assert result.loc[0, "Test Accuracy"] == pytest.approx(0.75)


# Edge case: all labels are negative
def test_all_negative():
    result = calculate_test_scores(
        model_name="Dummy",
        validation_f1=0.0,
        y_true=[0, 0, 0, 0],
        y_pred=[0, 0, 0, 0],
    )

    assert result.loc[0, "Test F1"] == pytest.approx(0.0)
    assert result.loc[0, "Test Recall"] == pytest.approx(0.0)
    assert result.loc[0, "Test Accuracy"] == pytest.approx(1.0)


# Error Case: invalid model_name
@pytest.mark.parametrize("model_name", ["", "   ", 123, None])
def test_invalid_model_name(model_name):
    with pytest.raises(ValueError, match="non-empty string"):
        calculate_test_scores(
            model_name=model_name,
            validation_f1=0.9,
            y_true=[0, 1],
            y_pred=[0, 1],
        )


# Error Case: Invalid validation_f1
@pytest.mark.parametrize("validation_f1", [-0.1, 1.5, "abc", None])
def test_invalid_validation_f1(validation_f1):
    with pytest.raises(ValueError, match="number between 0 and 1"):
        calculate_test_scores(
            model_name="Decision Tree",
            validation_f1=validation_f1,
            y_true=[0, 1],
            y_pred=[0, 1],
        )


# Error Case: Invalid y_true, y_pred
@pytest.mark.parametrize(
    "y_true, y_pred, expected_error",
    [
        # Empty labels
        ([], [], "cannot be empty"),
        ([], [0, 1], "cannot be empty"),
        ([0, 1], [], "cannot be empty"),
        # Invalid labels
        ([0, 2], [0, 1], "Labels must be binary"),
        ([0, 1], [0, 2], "Labels must be binary"),
        ([0, -1], [0, 1], "Labels must be binary"),
        (["Fatal", "Non-Fatal"], [0, 1], "Labels must be binary"),
    ],
)
def test_invalid_labels(y_true, y_pred, expected_error):
    with pytest.raises(ValueError, match=expected_error):
        calculate_test_scores(
            model_name="Decision Tree",
            validation_f1=0.9,
            y_true=y_true,
            y_pred=y_pred,
        )


# Error Case: not matching y_true, y_pred
def test_mismatched_lengths():
    with pytest.raises(ValueError, match="same length"):
        calculate_test_scores(
            model_name="Decision Tree",
            validation_f1=0.9,
            y_true=[0, 1, 0, 1],
            y_pred=[0, 1],
        )
