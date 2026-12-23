# Inventory turnover check

Inventory turnover is unreliable when the cost-of-sales period and balance-sheet dates belong to different quarters. This calculator verifies the reporting basis, converts input scales and derives days held only when the appropriate balances bracket the cost period.

```sh
python inventory_turnover_check.py example.json
```

[Example input](example.json) covers the 90-day period from 1 January to 31 March 2026. Opening inventory is 90,000, closing inventory 110,000 and cost of sales 450,000 after scale normalization.

The two-point average inventory is 100,000, implying 4.5 turns in the period, 20 days held and a linearly scaled 365-day equivalent of 18.25 turns. Input source labels stay in the result.

## Why the date check matters

The opening date must be one calendar day before the cost-of-sales period and the closing date must equal the final day. Values must refer to the same entity, reporting scope and currency, with positive scale multipliers and nonnegative cost/stock magnitudes. A zero denominator is labelled unavailable rather than filled with a spurious value.

Average inventory is only a two-point proxy; seasonality, write-downs and cost classifications may affect comparability. The annual equivalent is a linear diagnostic, not a forecast. Background: [IAS 2 Inventories](https://www.ifrs.org/issued-standards/list-of-standards/ias-2-inventories/).

Python 3.10+; standard library, decimal-string output. `python -m unittest -v` runs the tests. MIT.
