# Lap board

The trackside program calls bell.receive(events) for an ordered meet. Each row holds a millisecond timestamp, sensor lane and runner. It returns the rows that count as laps. Each runner has a different tag in each lane. After a lap counts, the reader ignores further pulses for the same lane and runner up to and including the lane's settle time. Rejected pulses cannot extend that interval.

The timing crew certified the shortest possible second lap at each lane. An equipment test then found echoes. The fastest valid laps still have to count and the echoes must stop. Use the smallest necessary increase to each shipped settle time. Maintain the profiles in bell.py and the existing API. All times are nonnegative integer milliseconds. calibration.json contains the original shipped values, observed echoes and certification limits. Lanes are independent. Run python3 smoke.py.
