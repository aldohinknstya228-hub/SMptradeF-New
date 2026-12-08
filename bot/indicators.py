from dataclasses import dataclass
from typing import Optional


@dataclass
class IndicatorResult:
    ema50: Optional[float]
    ema200: Optional[float]
    rsi: Optional[float]
    macd: Optional[float]
    macd_signal: Optional[float]
    atr: Optional[float]
    trend: str
    explanation: str


class IndicatorEngine:

    def analyze(self, candles):
        if candles is None or len(candles) < 210:
            return IndicatorResult(
                None, None, None, None, None, None,
                "UNKNOWN",
                "Недостаточно данных для расчёта индикаторов"
            )

        highs = [float(c["high"]) for c in candles]
        lows = [float(c["low"]) for c in candles]
        closes = [float(c["close"]) for c in candles]

        ema50 = self._ema(closes, 50)
        ema200 = self._ema(closes, 200)

        rsi = self._rsi(closes, 14)

        macd_values = self._macd(closes)
        macd = macd_values[-1]
        macd_signal = self._ema(macd_values, 9)

        atr = self._atr(highs, lows, closes, 14)

        if ema50 > ema200:
            trend = "BULLISH"
        elif ema50 < ema200:
            trend = "BEARISH"
        else:
            trend = "NEUTRAL"

        explanation = (
            f"EMA50={ema50:.5f}; "
            f"EMA200={ema200:.5f}; "
            f"RSI={rsi:.2f}; "
            f"MACD={macd:.5f}; "
            f"ATR={atr:.5f}"
        )

        return IndicatorResult(
            ema50=ema50,
            ema200=ema200,
            rsi=rsi,
            macd=macd,
            macd_signal=macd_signal,
            atr=atr,
            trend=trend,
            explanation=explanation
        )

    @staticmethod
    def _ema(values, period):
        multiplier = 2 / (period + 1)
        ema = sum(values[:period]) / period

        for value in values[period:]:
            ema = (
                value * multiplier
                + ema * (1 - multiplier)
            )

        return ema

    @staticmethod
    def _rsi(closes, period):
        gains = []
        losses = []

        for i in range(1, len(closes)):
            change = closes[i] - closes[i - 1]
            gains.append(max(change, 0))
            losses.append(max(-change, 0))

        avg_gain = sum(gains[:period]) / period
        avg_loss = sum(losses[:period]) / period

        for i in range(period, len(gains)):
            avg_gain = (
                avg_gain * (period - 1) + gains[i]
            ) / period

            avg_loss = (
                avg_loss * (period - 1) + losses[i]
            ) / period

        if avg_loss == 0:
            return 100.0

        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))

    @staticmethod
    def _macd(closes):
        def ema_series(values, period):
            result = []
            multiplier = 2 / (period + 1)
            current = sum(values[:period]) / period

            result.extend([current] * (period - 1))
            result.append(current)

            for value in values[period:]:
                current = (
                    value * multiplier
                    + current * (1 - multiplier)
                )
                result.append(current)

            return result

        fast = ema_series(closes, 12)
        slow = ema_series(closes, 26)

        return [
            fast[i] - slow[i]
            for i in range(len(closes))
        ]

    @staticmethod
    def _atr(highs, lows, closes, period):
        true_ranges = []

        for i in range(1, len(closes)):
            true_range = max(
                highs[i] - lows[i],
                abs(highs[i] - closes[i - 1]),
                abs(lows[i] - closes[i - 1])
            )
            true_ranges.append(true_range)

        atr = sum(true_ranges[:period]) / period

        for value in true_ranges[period:]:
            atr = (
                atr * (period - 1) + value
            ) / period

        return atr
