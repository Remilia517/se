import pytest
from app.tools import calculate, compare_numbers, create_plan

def test_calculate():
    assert calculate(2, 3, "multiply") == 6
    assert calculate(8, 2, "divide") == 4

def test_divide_by_zero():
    with pytest.raises(ValueError):
        calculate(1, 0, "divide")

def test_compare():
    assert compare_numbers(10, 8, "greater_than") is True
    assert compare_numbers(10, 10, "equal") is True

def test_plan():
    result = create_plan("寫報告", ["蒐集資料", "整理內容"])
    assert result["status"] == "planned"
    assert len(result["steps"]) == 2
