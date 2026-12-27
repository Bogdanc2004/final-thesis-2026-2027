# Evaluation Methodology, Metrics & Testing Plan

This document defines the evaluation metrics, software testing methodology, and comparative experiment protocol for **Planterra** (*Smart IoT Irrigation and Nutrient Dosing System Using Computer Vision and Machine Learning*). All metrics and testing practices are grounded in the reference studies in [literature.md](literature.md) (#1–#10), the objectives in [project.md](project.md), and the milestones in [biweekly-plan.md](biweekly-plan.md) (Stages 10–14).

---

## 1. Evaluation Metrics

### 1.1 Machine Learning & Computer Vision Classification Metrics
Used to evaluate the **MobileNetV2** Computer Vision model (plant health: healthy, possible leaf diseases, nutrient deficiency, excess nutrients / over-fertilization) and the **Random Forest** multimodal decision classifier, following [literature.md](literature.md) (#1, #5, #7, #8):

- **Confusion Matrix** ($TP, TN, FP, FN$ per class) — identifies specific misclassifications (especially false positives that could trigger unnecessary nutrient dosing or false negatives missing disease/excess-nutrient warnings).
- **Accuracy:**
  $$\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}$$
- **Precision:**
  $$\text{Precision} = \frac{TP}{TP + FP}$$
- **Recall:**
  $$\text{Recall} = \frac{TP}{TP + FN}$$
- **F1-Score:**
  $$\text{F1-Score} = \frac{2 \times \text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$$
- **Matthews Correlation Coefficient (MCC)** (per #1, robust for imbalanced classes):
  $$\text{MCC} = \frac{TP \times TN - FP \times FN}{\sqrt{(TP + FN)(TN + FP)(TP + FP)(TN + FN)}}$$

**Project Targets (from [project.md](project.md) O2) & Literature References:**
- **Target:** Classification Accuracy $\ge 90\%$, F1-Score $\ge 0.88$.
- **Literature Baselines (from [literature.md](literature.md)):**
  - #1 (Random Forest on RPi 4): Accuracy `92.1%`, F1-Score `0.91`, MCC `0.90`.
  - #5 (PND-Net with MobileNet-V2 / CNN backbones): Top-1 Accuracy `84.30%–96.18%`.
  - #7 (MobileNetV2 on PlantVillage, 224×224 px, 80/20 split, batch size 16): Accuracy `95.94%`.
  - #8 (PRISMA review): RGB/CNN disease detection `91%–98%` Accuracy; multimodal fusion outperforms unimodal models.

---

### 1.2 Sensor Calibration Metrics
Used to validate gravimetric calibration of the capacitive soil moisture sensor connected to the **ADS1115** ADC (`sensors.py`), following [literature.md](literature.md) (#2, #6):

- **Coefficient of Determination ($R^2$)** — target $R^2 \ge 0.85$ (per #6: $R^2 = 0.85\text{–}0.87$; #2: $R^2 = 0.98$).
- **Root Mean Squared Error (RMSE)** — target $\text{RMSE} \le 5\%$ (per #6: $\text{RMSE} = 4.5\%\text{–}4.9\%$).
- **Mean Squared Error (MSE)** (per #2).

---

### 1.3 Latency & Edge Performance Metrics
Used to benchmark local Edge inference on **Raspberry Pi 5 (8 GB)** against cloud processing and quantized model variants, following [literature.md](literature.md) (#2, #5, #9, #10):

- **CV Inference Latency (ms/image):** End-to-end preprocessing + MobileNetV2 forward pass on Raspberry Pi 5 CPU, comparing FP32 vs. INT8 Post-Training Quantization (PTQ context from #9, #10). Target from [project.md](project.md) O2: $< 200\text{ ms}$/image.
- **ML Decision Latency (ms/cycle):** Sensor fusion + Random Forest inference + safety lockout check in `decision.py`.
- **Edge vs. Cloud Response Time & Latency (ms):** Local edge execution loop vs. round-trip communication through AWS IoT Core (modeled on #2, which reported a `74.09%` response-time reduction and `77.85%` latency reduction on Edge vs. Cloud).
- **Dashboard Initial Load Time (s):** Read-only web dashboard served via S3 + CloudFront (target $< 2\text{ s}$ from [project.md](project.md) O4).

---

### 1.4 Raspberry Pi 5 Resource & Power Consumption Metrics
Addressing the literature gap on edge resource/energy consistency noted in #8 and following the profiling approach in #2 and #10:

- **CPU Utilization (%):** Average and peak CPU load across all cores during idle, sensor polling, and CV+ML inference (reference from #2: `40%` CPU on RPi 4).
- **RAM Usage (MB & %):** Resident memory footprint of the edge Python service + loaded MobileNetV2 and Random Forest models (reference from #2: `31.2%` RAM on RPi 4).
- **Power & Energy Consumption (W & mJ/inference):** Measured power draw of the Raspberry Pi 5 across operating states (idle, active sensing/MQTT publish, CV inference) and energy per inference (reference from #10 on RPi 4B INT8: `9.2–12.3 mJ`).

---

## 2. Software Testing Strategy (White-Box & Black-Box)

Modeled on the validation methodology in [literature.md](literature.md) (#4) and planned for Stages 10–11 in [biweekly-plan.md](biweekly-plan.md).

### 2.1 White-Box Testing (Automated Unit & Integration Tests — `tests/`)
Implemented with `pytest` (Python edge modules on `Implementation` branch) and `Vitest` / `Jest` (React + Vite frontend):

| Target Module | Test Cases |
| :--- | :--- |
| `config.py` | Environment variable loading via `Config.from_env()`, default fallbacks, invalid type handling (`_get_int`, `_get_float`, `_get_bool`), and `aws_configured` property checks. |
| `sensors.py` | `humidity_map()` clamping to `[0.0, 100.0]` and raising `ValueError` when `max_value == min_value`; `DHT11Sensor.read()` retry logic on `OSError`/`ValueError`; `SensorSuite.read()` returning `None` on failed DHT reads; ADS1115 soil moisture and photoresistor (LDR) channel reads (mocked). |
| `actuator.py` | Independent control of the **6V water pump** relay and **6V nutrient pump** relay (`turn_on`, `turn_off`, `run_cycle`), duration bounds, early cancellation via `stop_event`, and guaranteed OFF state on exit/error. |
| `decision.py` | `ThresholdDecisionEngine` baseline behavior; multimodal **Random Forest + CV** decision mapping; safety lockouts preventing nutrient pump activation when CV flags possible disease or excess nutrients / over-fertilization, and enforcing dosing cooldowns. |
| `telemetry.py` | JSON payload serialization for sensor readings, CV labels, and relay state events; graceful handling when AWS credentials are missing or MQTT connection fails. |
| Frontend Dashboard (`React + Vite`) | Component unit tests (Radix UI / Tailwind CSS views), API response parsing, alert badge rendering (disease / deficiency / excess nutrients), and `i18next` language switching. |

### 2.2 Black-Box Testing (Functional, Hardware, Failover & UI/UX)

| Test Scenario | Procedure | Expected Result |
| :--- | :--- | :--- |
| **End-to-End Pot Cycle** | Trigger a full sensing + leaf image capture cycle on Raspberry Pi 5 with dry soil / nutrient-deficient input. | Correct 6V pump relay activates for bounded duration; telemetry and CV diagnosis appear in DynamoDB and on the web dashboard. |
| **Offline Autonomy / Wi-Fi Failover** (#2, #4) | Disconnect Raspberry Pi 5 from Wi-Fi while the edge service runs; restore connectivity after multiple cycles. | Local sensing, CV/ML inference, and pump control continue without crashing or blocking; MQTT telemetry resumes cleanly once Wi-Fi returns. |
| **Pump Fail-Safe Shutdown** (`main.py`) | Send `SIGINT` / `SIGTERM` or induce an exception while a pump relay is active. | Both 6V pump relays immediately turn OFF (`actuator.py` / `finally` block in `main.py`). |
| **Over-Fertilization & Disease Lockout** | Provide test leaf images exhibiting disease symptoms or excess-nutrient burn alongside dry soil. | Nutrient pump relay stays locked OFF; warning flag is emitted in telemetry and shown in the dashboard. |
| **Lighting Gate (Photoresistor / LDR)** | Test CV trigger under dark vs. illuminated indoor conditions. | Low ambient light detected by LDR prevents unreliable nighttime CV classifications. |
| **Responsive UI/UX & i18n** (#4) | Inspect the S3/CloudFront web dashboard on desktop and mobile viewports; switch languages via `i18next`. | Clean responsive layout, readable historical charts/logs, read-only enforcement (no remote pump controls), initial load $< 2\text{ s}$. |

---

## 3. Comparative Experiments & Results Templates

Experimental measurements will be collected in `results/` during **Stages 12–14 (W23–W28)** as scheduled in [biweekly-plan.md](biweekly-plan.md).

### 3.1 CV & ML Model Classification Results

| Model / Variant | Accuracy | Precision | Recall | F1-Score | MCC | Confusion Matrix |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| MobileNetV2 (FP32) | *TBD (W25–W28)* | *TBD* | *TBD* | *TBD* | *TBD* | `results/` |
| MobileNetV2 (INT8 PTQ) | *TBD (W25–W28)* | *TBD* | *TBD* | *TBD* | *TBD* | `results/` |
| Random Forest (Multimodal Decision) | *TBD (W25–W28)* | *TBD* | *TBD* | *TBD* | *TBD* | `results/` |

### 3.2 Capacitive Soil Moisture Calibration (ADS1115)

| Substrate | Samples ($N$) | $R^2$ | RMSE (%) | Notes |
| :--- | :---: | :---: | :---: | :--- |
| Indoor potting soil | *TBD (W13–W14)* | *TBD (target $\ge 0.85$)* | *TBD (target $\le 5\%$)* | Gravimetric calibration |

### 3.3 Raspberry Pi 5 Latency & Consumption Profiling

| Workload / Mode | Latency (ms) | CPU Usage (%) | RAM Usage (MB / %) | Power / Energy (W / mJ) |
| :--- | :---: | :---: | :---: | :---: |
| Idle Edge Service | — | *TBD* | *TBD* | *TBD* |
| Sensor Polling + MQTT Publish | *TBD* | *TBD* | *TBD* | *TBD* |
| MobileNetV2 Inference (FP32) | *TBD* | *TBD* | *TBD* | *TBD* |
| MobileNetV2 Inference (INT8) | *TBD* | *TBD* | *TBD* | *TBD* |
| Edge Full Loop vs. Cloud Round-Trip | *TBD* | *TBD* | *TBD* | *TBD* |

### 3.4 Irrigation & Nutrient Control Comparison (Baseline vs. Proposed)

| Strategy | Water Used | Nutrient Doses | False / Unsafe Doses | Offline Operation |
| :--- | :---: | :---: | :---: | :---: |
| Fixed-Timer / Threshold Baseline (`ThresholdDecisionEngine`) | *TBD (W25–W26)* | *TBD* | *TBD* | Yes (no CV health checks) |
| Multimodal ML + CV (`MobileNetV2` + `Random Forest` + Lockouts) | *TBD (W25–W26)* | *TBD* | *TBD* | Yes (full local autonomy) |
