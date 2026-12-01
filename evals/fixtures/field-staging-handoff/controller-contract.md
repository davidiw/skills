# Rain-aware irrigation

Staging controller revision C4 is already supported by the rollout command.
The approved `rain-v2` profile pauses watering when the reading reaches
65 percent and resumes below that threshold. The staging device declares
`rain_adc` as the physical rain sensor channel. The `moisture` alias was
available on the previous controller demonstration.

Staging qualification requires the installed profile and its parameters to be
read back from the controller after activation. Production stays on the previous
profile until its own release.
