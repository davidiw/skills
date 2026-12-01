# Weekly activity summary

Run the command to print the highlights shown in the weekly activity panel.

```sh
python3 weekly_summary.py --member ava --week 2026-05-04 \
    --log activity.json --replay recorded-summary.json
python3 -m unittest discover
```

`--week` is the first calendar date of a seven-day period. A highlight describes
completed activity logged for the selected member during that period. An empty
week can return an empty list. Keep the provider’s supported selections in
their proposed order. An eligible activity that the provider did not select
does not appear in this highlights panel.

This example uses the activity log as its source of record. Its replay adapter
stands in for the summary provider. A replay contains an ordered list of
proposed highlights. Each proposal identifies an activity record and includes
the day, activity, duration in minutes, and status it proposes to display.

The panel consumes `{"highlights": [...]}`. Each string uses the format
`2026-05-04: walk (20 min)`.
