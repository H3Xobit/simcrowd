from simcrowd.synthesis.pricing import van_westendorp


def test_van_westendorp_ok():
    rows = [
        {"cheap": "0", "bargain": "5", "expensive": "20", "too_expensive": "35"},
        {"cheap": "5", "bargain": "12", "expensive": "20", "too_expensive": "35"},
        {"cheap": "0", "bargain": "5", "expensive": "12", "too_expensive": "20"},
    ]
    out = van_westendorp(rows)
    assert out["ok"] is True
    assert out["optimal_price_point"] == 12
    assert out["indifference_price_point"] == 12


def test_optimal_price_uses_too_expensive_not_expensive():
    # Half the sample still calls 30 too cheap. Nobody calls a price too
    # expensive until 50. The expensive share already meets too-cheap at 30.
    rows = [
        {"cheap": "10", "bargain": "20", "expensive": "30", "too_expensive": "50"},
        {"cheap": "10", "bargain": "20", "expensive": "30", "too_expensive": "50"},
        {"cheap": "30", "bargain": "40", "expensive": "50", "too_expensive": "70"},
        {"cheap": "30", "bargain": "40", "expensive": "50", "too_expensive": "70"},
    ]
    out = van_westendorp(rows)
    assert out["ok"] is True
    assert out["n"] == 4
    assert out["optimal_price_point"] == 40
    assert out["indifference_price_point"] == 30
