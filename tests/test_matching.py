from decimal import Decimal
import pytest
from app.services.matching import calculate_matching

def test_default_matching_formula():
    result = calculate_matching({"tecnico":80,"comportamental":90,"experiencia":70,"formacao":100,"competencias":60})
    assert result.total == Decimal("80.00")
    assert "decisão final" in result.explanation

def test_invalid_weights_and_scores():
    with pytest.raises(ValueError): calculate_matching({"tecnico":101}, {"tecnico":100})
    with pytest.raises(ValueError): calculate_matching({"tecnico":101,"comportamental":0,"experiencia":0,"formacao":0,"competencias":0})

