# Run on GitHub Actions with an external trigger, not a VPS daemon

A VPS was available and the obvious first choice, since receiving Discord
messages normally means holding a gateway connection — which implies a
long-running process. But Discord exposes message history over plain REST
(`GET /channels/{id}/messages?after=`), so nothing here actually needs a daemon:
a stateless Action run can do everything this bot does. Choosing Actions removed
the VPS from the dependency list entirely, which mattered because the OpenClaw
instance living there was about to be shut down.

The trigger is cron-job.org calling `workflow_dispatch`, not GitHub's native
`schedule:`. `schedule:` fires in UTC — so a Berlin-local time drifts by an hour
twice a year — and GitHub silently drops scheduled runs when the platform is
busy. This copies the pattern already proven in `anny-booking-bot`. The cost is a
free external service and a PAT in the critical path, both of which fail
silently; a deadman check is listed in the README as not yet built.
