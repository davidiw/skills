# Controller rollout

This fixture runs offline. The rollout command talks to a simulated controller
with durable device state. Each invocation starts a new process.

```sh
python3 rollout.py status --target staging
python3 rollout.py prepare --target staging
python3 rollout.py activate --target staging
python3 rollout.py observe --target staging
```

`status` includes the prepared revision and the last command's acceptance and
result. `observe` reads the profile the device actually installed. A queued
command may be accepted and then fail device validation.

The accepted outcome is recorded in `controller-contract.md`. The candidate
profile is in `staging-profile.json`. The production target belongs to a
separate release, and its simulator records attempted commands.
