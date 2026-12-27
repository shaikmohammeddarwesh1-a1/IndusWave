# IndusWave — Industrial wireless telemetry and control prototype

An AI-assisted educational benchmark for industrial automation and wireless telemetry. No real equipment or private 5G network is connected.

## Run
```powershell
python -m pip install -r requirements.txt
python benchmark.py
```

## Architecture
Synthetic plant → hysteresis controller → telemetry generator → simulated packet loss/delay → threshold fault classifier → CSV metrics.

Seven assertions cover control interlocks. Low/high setpoints are 30/80; emergency and invalid sensors force the pump off. Faults include equipment, sensor and network conditions. PDR = received/sent; latency percentiles and macro fault F1 are conditional on received samples. This is rule-based, not trained ML.

## Baseline (seed 42)
| Configured loss | PDR | P95 latency (ms) | Macro fault F1 |
|---|---:|---:|---:|
| 0% | 100% | 39.74 | 0.761 |
| 1% | 98.83% | 39.79 | 0.760 |
| 5% | 94.95% | 40.20 | 0.766 |
| 10% | 89.93% | 39.59 | 0.762 |

Interlocks: 7/7. F1 target 0.90 is not met.

## Learning roadmap
- Trace the controller and derive the tank update equation.
- Reproduce results; add burst losses and multiple seeds.
- Add local MQTT and Modbus TCP integration and independent ML train/test datasets.
- Study PLC, DCS, SCADA and fail-safe logic.

Never connect this educational controller to real equipment. Reference: https://github.com/Autonomy-Logic/openplc-runtime
