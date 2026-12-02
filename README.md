[![make.fun](https://img.shields.io/badge/built%20on-make.fun-8B5CF6)](https://make.fun)
[![bounty](https://img.shields.io/badge/bounty-vibration--trend-blue)](https://make.fun/bounty/u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08)
[![ai-agents](https://img.shields.io/badge/agent-Hermes-orange)](https://hermes-agent.nousresearch.com)

# Vibration Trend Classifier

Trend classification and onset estimation for irregularly sampled vibration
series (make.fun bounty: u-quick-pika-95-7579-vibration-trend-classification-8b5c2a08).

Pure Python 3.13 standard library. `main.py` reads each `/input/<id>.in` JSON
line (timestamps + values) and writes the matching `/output/<id>.out`.

Approach:
- **Active-band floor**: the widest gap in the sorted log10 values separates
  the inactive low readings from the active band.
- **Change point**: largest cumulative-mean split of the active log values
  that keeps at least 14 days after the split.
- **Labels**: spike_recovery (tall early peak that recovers), sustained_rise
  (elevated tail keeps climbing), step_stable (persistent shift), no_change,
  insufficient_data (fewer than 15 active readings, < 14 days span, or a
  short elevated tail right at the end).
- **Onset**: midpoint of the adjacent active readings bracketing the first
  sustained departure (walked back for rises, snapped to the jump pair for
  spikes).
