from src.model import FEATURES, fairness_report, make_demo_data, train_model


def test_model_excludes_group_from_features():
    frame = make_demo_data()
    model = train_model(frame)
    assert set(FEATURES).isdisjoint({"group"})
    assert len(fairness_report(model, frame)) == 3


def test_fairness_report_has_bounded_rates():
    frame = make_demo_data()
    report = fairness_report(train_model(frame), frame)
    assert report["selection_rate"].between(0, 1).all()
    assert report["tpr"].between(0, 1).all()
