from services.budget import calculate_budget


def test_within_budget():
    result = calculate_budget(10000, 2000, 3000, 1500, 1000, 500)

    assert result["total"] == 8000
    assert result["remaining"] == 2000
    assert result["within_budget"] is True


def test_over_budget():
    result = calculate_budget(5000, 2000, 3000, 1500, 1000, 500)

    assert result["total"] == 8000
    assert result["remaining"] == -3000
    assert result["within_budget"] is False