from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


@dataclass(frozen=True)
class MatchingResult:
    total: Decimal
    components: dict[str, Decimal]
    explanation: str


DEFAULT_WEIGHTS = {"tecnico": 35, "comportamental": 25, "experiencia": 15, "formacao": 10, "competencias": 15}


def calculate_matching(scores: dict[str, float | Decimal], weights: dict[str, float | Decimal] | None = None) -> MatchingResult:
    weights = weights or DEFAULT_WEIGHTS
    if set(weights) != set(DEFAULT_WEIGHTS) or sum(Decimal(str(v)) for v in weights.values()) != 100:
        raise ValueError("Os pesos devem conter as cinco dimensões e somar 100%")
    if any(not 0 <= Decimal(str(scores.get(key, 0))) <= 100 for key in DEFAULT_WEIGHTS):
        raise ValueError("As notas devem estar entre 0 e 100")
    components = {key: (Decimal(str(scores.get(key, 0))) * Decimal(str(weights[key])) / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) for key in DEFAULT_WEIGHTS}
    total = sum(components.values()).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return MatchingResult(total, components, "Recomendação explicável; a decisão final pertence ao RH.")

