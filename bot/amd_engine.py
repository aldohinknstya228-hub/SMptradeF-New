from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Phase(str, Enum):
    X = "EXHAUSTION"
    A = "ACCUMULATION"
    M = "MANIPULATION"
    D = "DISTRIBUTION"
    UNKNOWN = "UNKNOWN"


class Sequence(str, Enum):
    AMD_X = "AMD-X"
    X_AMD = "X-AMD"
    INCOMPLETE = "INCOMPLETE"
    UNKNOWN = "UNKNOWN"


@dataclass
class PhaseResult:
    phase: Phase
    sequence: Sequence
    direction: str
    confidence: float
    explanation: str
    next_phase: Optional[Phase] = None


class AMDXEngine:

    def __init__(self):
        self.history = []

    def detect(self, candles):
        """
        candles: список свечей с полями
        open, high, low, close
        """
        if candles is None or len(candles) < 50:
            return PhaseResult(
                Phase.UNKNOWN,
                Sequence.UNKNOWN,
                "NEUTRAL",
                0.0,
                "Недостаточно рыночных данных"
            )

        highs = [float(c["high"]) for c in candles]
        lows = [float(c["low"]) for c in candles]
        closes = [float(c["close"]) for c in candles]

        recent_high = max(highs[-20:])
        recent_low = min(lows[-20:])

        previous_high = max(highs[-40:-20])
        previous_low = min(lows[-40:-20])

        current_range = recent_high - recent_low
        previous_range = previous_high - previous_low

        if current_range <= 0:
            return self._unknown("Некорректный диапазон цен")

        direction = "NEUTRAL"

        if closes[-1] > closes[-10]:
            direction = "BULLISH"
        elif closes[-1] < closes[-10]:
            direction = "BEARISH"

        compression = (
            current_range < previous_range * 0.75
        )

        liquidity_sweep_high = (
            highs[-1] > previous_high
            and closes[-1] < previous_high
        )

        liquidity_sweep_low = (
            lows[-1] < previous_low
            and closes[-1] > previous_low
        )

        breakout = (
            closes[-1] > previous_high
            or closes[-1] < previous_low
        )

        exhaustion = self._detect_exhaustion(
            closes, highs, lows
        )

        if exhaustion:
            phase = Phase.X
            explanation = (
                "Обнаружены признаки ослабления "
                "предыдущего движения"
            )
            next_phase = Phase.A

        elif compression:
            phase = Phase.A
            explanation = (
                "Обнаружено сжатие цены и формирование диапазона"
            )
            next_phase = Phase.M

        elif liquidity_sweep_high or liquidity_sweep_low:
            phase = Phase.M
            explanation = (
                "Обнаружен вероятный захват ликвидности"
            )
            next_phase = Phase.D

        elif breakout:
            phase = Phase.D
            explanation = (
                "Обнаружен выход цены за предыдущий диапазон"
            )
            next_phase = Phase.X

        else:
            return self._unknown(
                "Недостаточно подтверждений для определения фазы"
            )

        self.history.append(phase)

        sequence = self._detect_sequence()

        confidence = self._confidence(
            phase,
            compression,
            breakout,
            liquidity_sweep_high or liquidity_sweep_low,
            exhaustion
        )

        return PhaseResult(
            phase=phase,
            sequence=sequence,
            direction=direction,
            confidence=confidence,
            explanation=explanation,
            next_phase=next_phase
        )

    def _detect_exhaustion(self, closes, highs, lows):
        movement = abs(closes[-1] - closes[-10])
        previous_movement = abs(closes[-10] - closes[-20])

        if previous_movement == 0:
            return False

        return (
            movement < previous_movement * 0.35
            and (
                highs[-1] < max(highs[-10:])
                or lows[-1] > min(lows[-10:])
            )
        )

    def _detect_sequence(self):
        phases = self.history[-4:]

        if len(phases) < 3:
            return Sequence.INCOMPLETE

        names = [phase.value for phase in phases]

        if names == [
            "ACCUMULATION",
            "MANIPULATION",
            "DISTRIBUTION",
            "EXHAUSTION"
        ]:
            return Sequence.AMD_X

        if names == [
            "EXHAUSTION",
            "ACCUMULATION",
            "MANIPULATION",
            "DISTRIBUTION"
        ]:
            return Sequence.X_AMD

        return Sequence.INCOMPLETE

    def _confidence(
        self,
        phase,
        compression,
        breakout,
        sweep,
        exhaustion
    ):
        score = 0.45

        if compression:
            score += 0.15

        if breakout:
            score += 0.15

        if sweep:
            score += 0.15

        if exhaustion:
            score += 0.10

        return min(score, 0.95)

    def _unknown(self, explanation):
        return PhaseResult(
            phase=Phase.UNKNOWN,
            sequence=Sequence.UNKNOWN,
            direction="NEUTRAL",
            confidence=0.0,
            explanation=explanation
        )
