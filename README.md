# csv-anomaly-watch

A small command-line tool that scans a column of operational data and flags the
values that do not fit. Point it at a daily orders export, a refund log, a
latency report, anything with a number that should stay in a normal range, and
it tells you which rows look off.

The flagging itself is plain statistics, not AI. It works out how far each value
sits from the column's average, measured in standard deviations, and flags
anything past a cutoff you set. That keeps it fast, cheap, and easy to trust.

There is an optional `--explain` flag that asks Claude to write a couple of
sentences about what was flagged, which is useful if this feeds a morning ops
summary. You only pay for a model call when you ask for that.

## Running it

```bash
pip install -r requirements.txt
python watch.py sample_data.csv orders
```

Tighten or loosen the sensitivity with a threshold. Lower catches more:

```bash
python watch.py sample_data.csv refunds --threshold 2.5
```

Add a plain-English note (needs an API key):

```bash
export ANTHROPIC_API_KEY=sk-ant-...
python watch.py sample_data.csv orders --explain
```

## What the sample shows

`sample_data.csv` has two weeks of orders and refunds. One day has a sharp drop
in orders and another has a spike in refunds. Run the commands above and the
tool picks both out.

## Where it fits

This is the cheap, boring first layer of operational monitoring. It catches the
obvious problems without any setup. For real deployments we wire the same idea
into live data and route the flags somewhere a person will see them. The model
only comes in for the explaining, which is the part it is actually good at.

## License

MIT.
