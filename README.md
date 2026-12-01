# Agentic workflow anomaly detection

A successful agent run can still be degraded: repeated tool calls, unexpected transitions or unusually long execution may indicate a regression before task success drops.

This independent, AI-assisted reference implementation uses synthetic traces. It is not employer code or a production monitor.

## First iteration

Fit separate baselines by workflow and version using previously observed successful traces. Median and median absolute deviation provide robust step-count and duration statistics. Unseen transitions and explicit failures are separate signals. Low-support or new workflow versions abstain rather than inherit an unrelated baseline.

```sh
python demo.py
python -m unittest discover -s tests -v
```

Python 3.10+, standard library only.

## Tradeoffs

The fixed MAD floors and thresholds are starting assumptions, not calibrated alert policies. Rare but valid branches can produce false positives; transition sets ignore order beyond adjacent pairs and do not model frequency. Fit must receive only historical baseline data. New versions need a burn-in period. Real deployments need tenant and request-type segmentation, sampling controls, privacy-safe traces, and a review of alert precision.

Next: windowed volume monitoring, input drift, evaluation degradation, and chronological incident-injection experiments.
