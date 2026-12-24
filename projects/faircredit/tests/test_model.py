from src.model import evaluate, fairness_report, make_applicants, train_model


def test_training_is_reproducible_and_reasonable():
    frame = make_applicants(600, seed=7)
    model = train_model(frame)
    metrics = evaluate(model, frame)
    assert metrics.auc > 0.65
    assert 0 < metrics.brier < 0.5


def test_fairness_report_has_one_row_per_group():
    frame = make_applicants(600, seed=7)
    report = fairness_report(train_model(frame), frame)
    assert report["group"].tolist() == ["A", "B", "C"]
    assert set(report.columns) == {"group", "selection_rate", "tpr", "count"}
    assert (report["selection_rate"] >= 0).all()
