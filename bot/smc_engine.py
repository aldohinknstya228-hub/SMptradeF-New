from dataclasses import dataclass
from typing import Optional


@dataclass
class SMCResult:
    trend: str
    bos: bool
    choch: bool
    bullish_fvg: bool
    bearish_fvg: bool
    bullish_order_block: bool
    bearish_order_block: bool
    liquidity_sweep_high: bool
    liquidity_sweep_low: bool
    explanation: str


class SMCEngine:

    def analyze(self, candles):
        if candles is None or len(candles) < 30:
            return self._empty(
                "Недостаточно свечей для анализа Smart Money"
            )

        highs = [float(c["high"]) for c in candles]
        lows = [float(c["low"]) for c in candles]
        opens = [float(c["open"]) for c in candles]
        closes = [float(c["close"]) for c in candles]

        recent_high = max(highs[-20:-1])
        recent_low = min(lows[-20:-1])

        current_close = closes[-1]
        previous_close = closes[-2]

        bos_bullish = (
            current_close > recent_high
        )

        bos_bearish = (
            current_close < recent_low
        )

        trend = "NEUTRAL"

        if bos_bullish:
            trend = "BULLISH"

        elif bos_bearish:
            trend = "BEARISH"

        previous_trend = self._previous_trend(
            highs[:-1],
            lows[:-1],
            closes[:-1]
        )

        choch = (
            previous_trend == "BULLISH"
            and bos_bearish
        ) or (
            previous_trend == "BEARISH"
            and bos_bullish
        )

        bullish_fvg = (
            len(candles) >= 3
            and lows[-1] > highs[-3]
        )

        bearish_fvg = (
            len(candles) >= 3
            and highs[-1] < lows[-3]
        )

        bullish_order_block = False
        bearish_order_block = False

        if len(candles) >= 4:
            bullish_order_block = (
                closes[-2] < opens[-2]
                and closes[-1] > highs[-2]
            )

            bearish_order_block = (
                closes[-2] > opens[-2]
                and closes[-1] < lows[-2]
            )

        liquidity_sweep_high = (
            highs[-1] > recent_high
            and current_close < recent_high
        )

        liquidity_sweep_low = (
            lows[-1] < recent_low
            and current_close > recent_low
        )

        signals = []

        if bos_bullish:
            signals.append("BOS вверх")

        if bos_bearish:
            signals.append("BOS вниз")

        if choch:
            signals.append("CHOCH — возможная смена структуры")

        if bullish_fvg:
            signals.append("Обнаружен Bullish FVG")

        if bearish_fvg:
            signals.append("Обнаружен Bearish FVG")

        if bullish_order_block:
            signals.append("Обнаружен Bullish Order Block")

        if bearish_order_block:
            signals.append("Обнаружен Bearish Order Block")

        if liquidity_sweep_high:
            signals.append("Снятие ликвидности сверху")

        if liquidity_sweep_low:
            signals.append("Снятие ликвидности снизу")

        explanation = (
            "; ".join(signals)
            if signals
            else "Явных подтверждений Smart Money нет"
        )

        return SMCResult(
            trend=trend,
            bos=bos_bullish or bos_bearish,
            choch=choch,
            bullish_fvg=bullish_fvg,
            bearish_fvg=bearish_fvg,
            bullish_order_block=bullish_order_block,
            bearish_order_block=bearish_order_block,
            liquidity_sweep_high=liquidity_sweep_high,
            liquidity_sweep_low=liquidity_sweep_low,
            explanation=explanation
        )

    def _previous_trend(self, highs, lows, closes):
        if len(closes) < 20:
            return "NEUTRAL"

        if closes[-1] > closes[-10]:
            return "BULLISH"

        if closes[-1] < closes[-10]:
            return "BEARISH"

        return "NEUTRAL"

    def _empty(self, explanation):
        return SMCResult(
            trend="NEUTRAL",
            bos=False,
            choch=False,
            bullish_fvg=False,
            bearish_fvg=False,
            bullish_order_block=False,
            bearish_order_block=False,
            liquidity_sweep_high=False,
            liquidity_sweep_low=False,
            explanation=explanation
        )
