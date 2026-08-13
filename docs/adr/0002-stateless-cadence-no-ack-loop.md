# Fixed cadence with no acknowledgement loop in v1

The better long-run design is an ack loop: the bot asks, you react ✅, and
`anchor_date` advances from what actually happened. It was cut from v1 anyway.
Acks need inbound polling, a bot token, the Message Content Intent, and state
committed back to the repo — a state machine that can rot, built before a single
real plant existed to test it against.

Instead each plant carries an `anchor_date` and an `interval_days`, and due-ness
is recomputed from scratch every run. Nothing is written back, so nothing can
drift out of sync, and the whole thing is pure date arithmetic that tests can
drive across DST and leap years without mocking a clock.

The trade-off is that `anchor_date` reflects assumption rather than reality: skip
a watering and the schedule keeps counting as though you hadn't. Acceptable while
the reminder is phrased as *check the soil* rather than *water now* — the human
is still the sensor, so a slightly wrong schedule produces a wasted glance, not a
dead plant.

A second consequence surfaced when the trigger moved to weekly: an exact-match
due test (`% interval == 0`) silently skips any plant whose due date falls
between runs. Due-ness is therefore a window — `% interval < run_every_days` —
and `run_every_days` must be kept in step with the cron-job.org cadence by hand.
