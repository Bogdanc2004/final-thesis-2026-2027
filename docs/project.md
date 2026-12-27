# Project Overview & Specification

**Project Title:** Smart IoT Irrigation and Nutrient Dosing System Using Computer Vision and Machine Learning  
**Device / Prototype Name:** Planterra  
**Author:** Comșa Bogdan-Gabriel  
**Thesis Advisor:** Conf. dr. ing. Răzvan Bogdan  
**Institution:** Politehnica University of Timișoara — Faculty of Automation and Computers, Department of Computers and Information Technology  
**Academic Year:** 2026–2027  

---

## 1. Context and Problem Statement

### Concrete Problem
Keeping indoor potted plants healthy in an apartment environment is a recurring challenge for everyday plant owners:

1. **Forgetting to water regularly:** Busy schedules frequently lead to inconsistent watering cycles, causing dehydration stress or compensatory overwatering.
2. **Being away from home:** During vacations, business trips, or holidays, owners must either rely on friends, family, or neighbors to visit and water their plants, or risk returning to damaged or dead plants.
3. **Lack of space for smart greenhouses:** Most apartment residents do not have space for a greenhouse or dedicated agricultural setup; they care for individual indoor pots placed on windowsills or in living spaces with variable natural light and indoor microclimates.
4. **Blind irrigation and fertilization risks:** Commercial low-cost watering timers and threshold-based devices water on fixed schedules without knowing the plant's species, actual physiological state, or microclimate. Equally important, adding liquid nutrients manually or on a rigid timer can cause either **nutrient deficiencies** (e.g., chlorosis/yellowing leaves) or **over-fertilization ("excess nutrients" / nutrient burn and substrate salt buildup)**, while early **leaf diseases** go unnoticed until the plant deteriorates.

### Target Audience
- **Urban apartment dwellers** (students, working professionals, frequent travelers) who keep indoor potted plants without space for a greenhouse and want reliable, autonomous care while at work or away from home.
- **Hobbyist indoor gardeners** seeking data-driven insights into soil moisture, light exposure, microclimate, and visual plant health from any browser or mobile device.

### Why It Matters & Positioning Against Existing Literature
The literature review in [literature.md](literature.md) (#1–#10) highlights clear gaps that this thesis addresses:
- **Beyond unimodal thresholds:** Existing CV-only systems operate on bare outdoor soil without nutrient dosing or sensor fusion (#1) or analyze leaf images offline without real-time analog sensor data (#5, #7). Conversely, sensor-only systems (#2, #6) cannot visually detect diseases, nutrient deficiencies, or excess-nutrient leaf burn. Systematic review evidence (#8) shows that **multimodal fusion** (Computer Vision + IoT sensors) improves accuracy and decision quality over unimodal models.
- **True Edge autonomy:** Cloud-dependent monitoring dashboards (#4) fail when internet connectivity drops. Offloading inference to an edge node reduces response time by ~74% and latency by ~78% while preserving offline operation (#2), with lightweight quantized CNNs (MobileNetV2) verified for CPU/edge execution (#5, #7, #9, #10).
- **Calibrated indoor sensing including light:** Low-cost capacitive soil sensors show 10–16% inter-sensor variability and require gravimetric calibration (#6). Moreover, none of the reviewed experimental systems combines visible ambient light sensing (photoresistor/LDR) with soil moisture, air temperature/humidity, and Computer Vision on an indoor pot.
- **Cloud reliability & security:** Comparative evaluation of IoT cloud vendors (#3) identifies **AWS** as the strongest fit for IoT connectivity (AWS IoT Core), security, and native NoSQL telemetry storage (DynamoDB).

---

## 2. Objectives and Expected Outcomes

| # | Measurable Objective | Target Metrics / Success Criteria | Verifiable Deliverables |
| :---: | :--- | :--- | :--- |
| **O1** | **Calibrated Multi-Sensor Acquisition & Dual-Circuit Actuation** | Read capacitive soil moisture (calibrated via ADS1115, target $R^2 \ge 0.85$, RMSE $\le 5\%$ per #6), ambient light (photoresistor via ADS1115), and air temperature/humidity (DHT11/DHT22) reliably on Raspberry Pi 5; independently actuate two physically separated 6V relay circuits (water pump vs. nutrient pump) with hardware/software fail-safes. | Assembled indoor pot prototype; modular edge drivers (`sensors.py`, `actuator.py`, `config.py`); gravimetric soil calibration curves & logs in `results/`. |
| **O2** | **Computer Vision Plant Health & Nutrient Diagnostics** | Fine-tune and deploy a lightweight **MobileNetV2** model (with INT8 post-training quantization option per #9, #10) on Raspberry Pi 5 to classify plant state: healthy, possible leaf diseases, nutrient deficiency, and over-fertilization / nutrient toxicity symptoms; target classification Accuracy $\ge 90\%$, F1-Score $\ge 0.88$, and edge inference latency $< 200\text{ ms}$/image. | Training & quantization scripts (`src/`); quantized MobileNetV2 model artifact; confusion matrix, Precision, Recall, F1-Score, MCC, and Raspberry Pi 5 latency/RAM profiling logs in `results/`. |
| **O3** | **Multimodal Edge Decision Engine & Offline Autonomy** | Fuse visual CV outputs with real-time sensor readings via a **Random Forest** classifier and rule-based safety guardrails (dosing cooldowns, over-fertilization lockout, max pump runtime) in `decision.py`; operate 100% autonomously during simulated Wi-Fi outages without missing scheduled checks or risking over-dosing. | Retrained Random Forest model + multimodal fusion pipeline (`decision.py`); comparative benchmark (fixed-timer/threshold vs. ML+CV water & nutrient usage); offline failover test logs. |
| **O4** | **Secure AWS Cloud Pipeline & Responsive Web Dashboard** | Publish telemetry, visual diagnosis summaries, and pump events over MQTT/TLS (port 8883) to AWS IoT Core, persist records in DynamoDB, expose read-only endpoints via API Gateway + Lambda, and serve a responsive **React + Vite** web dashboard (**Radix UI**, **Tailwind CSS**, **i18next**) via S3 + CloudFront with $< 2\text{ s}$ initial page load and full mobile/desktop responsiveness. | AWS IaC/setup documentation ([aws-config.md](../devops/aws-config.md)); Lambda + API Gateway backend; responsive multi-language React dashboard deployed on S3/CloudFront; UI screenshots. |
| **O5** | **Systematic Verification & Comparative Evaluation** | Execute automated **White-Box** unit/integration tests and **Black-Box** functional/UI/failover tests (modeled on #4), and evaluate the system using **Latency** (inference & Edge vs. Cloud), **Confusion Matrix**, **Precision & Recall**, **F1-Score**, and **Raspberry Pi 5 consumption** (CPU, RAM, and power/energy usage, modeled on #2, #10). | Automated test suite in `tests/`; finalized [evaluation.md](evaluation.md); reproducible charts, metrics tables, and final Bachelor's thesis manuscript. |

---

## 3. Solution and System Architecture

### System Overview
The proposed solution (**Planterra**) is an **Edge-first multimodal IoT system** designed for a single indoor potted plant. All real-time sensing, Computer Vision + Machine Learning inference, and water/nutrient actuation run locally on a **Raspberry Pi 5 (8 GB)** so the plant remains safely cared for even if home Wi-Fi drops. Telemetry, plant health alerts, and actuation logs are streamed securely to **AWS Cloud** and visualized through a **read-only responsive web dashboard**.

### Core Components

1. **Sensing & Visual Capture (Indoor Pot)**
   - **Capacitive Soil Moisture Sensor** and **Photoresistor (LDR)** read via the **ADS1115** ADC to measure calibrated soil moisture and ambient indoor light intensity.
   - **DHT11 / DHT22** sensor for ambient air temperature and relative humidity.
   - **Camera Module / Image Input** for capturing periodic leaf/canopy snapshots (with support for uploaded photos during evaluation).

2. **Edge Intelligence & Safety Control (Raspberry Pi 5 — 8 GB)**
   - **Computer Vision Inference (MobileNetV2):** Analyzes leaf images locally on CPU (leveraging INT8 quantization insights from #9 and #10) to detect:
     - Plant species / visual condition;
     - **Possible leaf diseases** (spots, blight, fungal/bacterial symptoms);
     - **Nutrient deficiency** (e.g., leaf yellowing / chlorosis);
     - **Excess nutrients / over-fertilization** (e.g., tip burn, scorched margins, salt stress indicators).
   - **Multimodal Fusion & Decision Engine (Random Forest + Safety Guardrails):** Combines the real-time sensor vector (calibrated soil moisture, air temperature, humidity, light level) with the CV health classification to output an action: *idle*, *water only*, *dose nutrients*, or *suppress dosing & raise alert*.
   - **Safety Lockouts:** If the CV model detects **possible disease** or **excess nutrients / over-fertilization**, the nutrient pump is automatically locked out and an alert flag is emitted to the dashboard; hard limits enforce maximum single-run pump duration, minimum cooldown intervals between nutrient doses, and fail-safe relay shutoff on process exit (`SIGINT`/`SIGTERM`).

3. **Dual-Circuit Actuation (6V Pumps)**
   - **Water Circuit (Relay 1 + 6V Water Pump):** Dedicated to clean water irrigation from the water reservoir.
   - **Nutrient Circuit (Relay 2 + 6V Nutrient Dosing Pump):** Separate relay circuit dedicated to liquid nutrient dosing; triggered only when visual + sensor cues confirm deficiency and safety cooldowns allow dosing.

4. **AWS Cloud Pipeline**
   - **AWS IoT Core:** Receives JSON telemetry payloads over **MQTT + mutual TLS (X.509 certificates, port 8883)**.
   - **AWS IoT Rules → Amazon DynamoDB:** Routes and persists timestamped sensor readings, CV diagnostic labels/confidence scores, alerts, and pump actuation events.
   - **Amazon S3:** Stores optional plant snapshots and hosts the static production bundle of the web dashboard.
   - **AWS Lambda + Amazon API Gateway:** Serverless HTTPS REST API querying DynamoDB for the frontend.
   - **Amazon CloudFront:** Serves the S3-hosted React dashboard over HTTPS with CDN caching.

5. **Presentation Layer (Responsive Web Dashboard)**
   - **Read-Only Web App** built with **React + Vite**, **Radix UI**, **Tailwind CSS**, and **i18next** (multi-language support, e.g., English & Romanian).
   - Displays live pot status, historical charts (soil moisture, temperature, humidity, light), latest CV diagnosis (healthy / disease warning / nutrient deficiency / excess-nutrient warning), and water vs. nutrient pump history.

### Communication & Data Flow
*(Detailed system diagrams will be documented separately in [arhitecture.md](arhitecture.md).)*

1. On each cycle, `sensors.py` collects calibrated soil moisture, ambient light, and air temperature/humidity, while the CV module captures/loads a leaf image and runs local **MobileNetV2** inference.
2. `decision.py` fuses sensor readings with CV predictions via the **Random Forest** model and safety lockouts, then triggers `actuator.py` for either the **6V Water Pump** circuit, the **6V Nutrient Pump** circuit, or neither.
3. `telemetry.py` publishes sensor readings, CV diagnosis, alerts, and pump events to **AWS IoT Core** over MQTT/TLS. If Wi-Fi/internet is unavailable, local sensing, inference, and actuation continue unaffected.
4. **AWS IoT Rules** persist telemetry in **DynamoDB**; the **CloudFront + S3** web dashboard fetches read-only data through **API Gateway + Lambda** over HTTPS.

---

## 4. Hardware, Software, and Licenses

*(Component pricing and cloud cost details will be added progressively as the prototype is finalized.)*

### 4.1 Hardware Components

| Component | Role in System | Qty |
| :--- | :--- | :---: |
| **Raspberry Pi 5 (8 GB RAM)** + microSD + 5V/5A PSU | Edge IoT compute node (sensor polling, CV/ML inference, relay control, MQTT) | 1 |
| **ADS1115 (16-bit, 4-ch I²C ADC)** | Converts analog signals from soil moisture sensor & photoresistor | 1 |
| **Capacitive Soil Moisture Sensor** | Measures substrate volumetric water content (gravimetrically calibrated) | 1 |
| **DHT11 / DHT22** | Measures ambient indoor air temperature and relative humidity | 1 |
| **Photoresistor (LDR)** + resistor | Measures indoor ambient light intensity via ADS1115 | 1 |
| **Camera Module** (RPi Camera / USB Webcam) | Captures leaf images for MobileNetV2 Computer Vision inference | 1 |
| **Separate Relay Modules** | Independent switching for the water pump circuit and the nutrient pump circuit | 2 |
| **6V DC Mini Pumps** (1× Water, 1× Nutrient Dosing) + tubing | Independent delivery of clean water and liquid fertilizer | 2 |
| **External 6V DC Power Supply** + protection/wiring | Isolated power rail for the 6V pumps | 1 set |
| **Indoor Plant Pot + Reservoirs + Test Plant** | Physical indoor testbed | 1 set |

### 4.2 Software Stack, Platforms, and Licenses

| Layer | Technology / Library | Purpose | License |
| :--- | :--- | :--- | :--- |
| **Edge OS & Runtime** | Raspberry Pi OS (64-bit Bookworm), Python 3.11+ | Local runtime, `systemd` service management, Linux IIO driver | GPL / PSF (Open Source) |
| **Edge Hardware I/O** | `adafruit-extended-bus`, `adafruit-circuitpython-ads1x15`, `gpiozero`, `lgpio`, `python-dotenv` | I²C ADS1115 acquisition, GPIO relay control, config management | MIT / BSD-3-Clause / Unlicense |
| **Edge ML & CV** | `scikit-learn`, `pandas`, `numpy`, `PyTorch` / `ONNX Runtime` (or `tflite-runtime`), `OpenCV`, `Pillow` | Random Forest fusion, MobileNetV2 training/INT8 inference, image preprocessing | BSD-3-Clause / MIT / Apache 2.0 |
| **Edge Telemetry** | `paho-mqtt` (`>=1.6.1,<2.0`) | Mutual-TLS MQTT publishing to AWS IoT Core | EPL-2.0 / EDL-1.0 |
| **Cloud Backend** | **AWS IoT Core**, **AWS Lambda**, **Amazon API Gateway**, **Amazon DynamoDB** | Secure MQTT ingestion, serverless API, NoSQL telemetry storage | AWS Commercial (Free Tier / PAYG) |
| **Cloud Hosting & CDN** | **Amazon S3**, **Amazon CloudFront** | Static web dashboard hosting, optional image storage, HTTPS CDN | AWS Commercial (Free Tier / PAYG) |
| **Frontend Dashboard** | **React**, **Vite**, **Radix UI**, **Tailwind CSS**, **i18next** | Responsive, accessible, multi-language read-only monitoring UI | MIT |
| **Testing & DevOps** | `pytest`, `Jest` / `Vitest`, Git & GitHub | White-Box unit/integration tests, version control (`main`, `Research`, `Implementation`) | MIT / GPL-2.0 |

---

## 5. Feasibility, Scope, and Technical Risks

### 5.1 Scope Boundaries (Included vs. Excluded)

| Included (In Scope) | Excluded (Out of Scope) |
| :--- | :--- |
| Single indoor potted plant prototype with calibrated capacitive soil moisture, DHT11/DHT22, photoresistor (LDR), and camera. | Multi-zone commercial greenhouse deployment, LoRaWAN/Zigbee WSN meshes, or multi-pot robotic gantry systems. |
| Dual physically separated 6V relay + pump circuits (clean water vs. liquid nutrient dosing) with local fail-safe lockouts. | Direct remote actuation (start/stop pumps) from the web dashboard (kept strictly **read-only** for safety and security). |
| Local Edge inference on Raspberry Pi 5 combining MobileNetV2 CV (plant health, possible diseases, nutrient deficiency, over-fertilization) with Random Forest sensor fusion. | On-device deep neural network training on the Raspberry Pi (training is performed offline on PC/GPU, then deployed to the edge per #2, #7). |
| Secure AWS Cloud pipeline (IoT Core, DynamoDB, Lambda, API Gateway, S3, CloudFront) and responsive React + Vite dashboard (Radix UI, Tailwind CSS, i18next). | Native iOS/Android mobile apps (covered via mobile-responsive web design) and paid commercial SMS/push notification gateways. |
| Automated White-Box tests, Black-Box UI/failover tests, and quantitative benchmarks (water/nutrient savings, ML metrics, Edge latency & CPU/RAM load). | Long-term multi-season agronomic yield trials or chemical lab analysis of soil NPK/EC/pH probes. |

### 5.2 Available Resources & Project Readiness
- **Hardware & Compute:** Raspberry Pi 5 (8 GB), core sensor kit (capacitive soil sensor, DHT11/DHT22, ADS1115, photoresistor, relay circuits, 6V pumps), and personal workstation for offline MobileNetV2/Random Forest training.
- **Software Head Start:** Phase 1 of the Raspberry Pi edge software (`config.py`, `sensors.py`, `actuator.py`, `decision.py`, `telemetry.py`, `main.py`, `Makefile`, `requirements.txt`) is already implemented and structured on the `Implementation` branch (commit `146c684`).
- **Literature & Plan:** All 10 peer-reviewed reference papers are synthesized in [literature.md](literature.md), and the 32-week milestone roadmap (Oct 2026 – Jun 2027) is tracked in [biweekly-plan.md](biweekly-plan.md).
- **Academic & Cloud Access:** Regular advisor checkpoints at UPT and active AWS account for serverless cloud deployment.

### 5.3 Technical Risks and Mitigations

| Risk | Impact | Likelihood | Mitigation Strategy |
| :--- | :---: | :---: | :--- |
| **Capacitive soil sensor variability & drift** (#6 shows 10–16% inter-sensor spread) | High | High | Perform gravimetric calibration specifically for the target indoor potting soil and exact sensor + ADS1115 setup; store calibrated dry/wet endpoints in `.env`. |
| **Over-fertilization / excess nutrients or runaway pump** (hardware/software fault) | High | Medium | Physically separate 6V water and nutrient relay circuits; enforce hard software caps (max pump runtime, multi-day nutrient cooldown, automatic lockout when CV detects excess nutrients or disease) and fail-safe relay OFF on `SIGINT`/`SIGTERM`/exceptions. |
| **Electrical interference / voltage drop from 6V inductive pumps** | High | Medium | Power both 6V pumps from a dedicated external 6V supply isolated from the Raspberry Pi 5V rail, using opto-isolated relays and flyback diodes across pump terminals. |
| **Indoor lighting variation affecting CV & photoresistor** | Medium | High | Use the photoresistor (LDR) to verify adequate illumination before triggering CV inference (skipping dark nighttime captures) and apply data augmentation (brightness/contrast/rotation) during MobileNetV2 training. |
| **Limited public datasets for indoor over-fertilization / toxicity classes** (#8) | Medium | Medium | Combine established datasets (e.g., PlantVillage #7, PlantDoc / nutrient deficiency datasets #5) with targeted indoor leaf images and fine-tune MobileNetV2; treat uncertain CV outputs conservatively (warn user without dosing nutrients). |
| **Quantization accuracy drop or CPU/RAM bottleneck on Edge** (#9, #10) | Medium | Low | Benchmark FP32 vs. INT8 MobileNetV2 on Raspberry Pi 5 (8 GB has ample RAM and strong quad-core Cortex-A76); keep INT8 only if F1/Accuracy degradation remains $< 1\text{–}2\%$. |
| **Home Wi-Fi / internet outage while user is away** (#2, #4) | Medium | Medium | Keep 100% of sensing, CV/ML inference, and pump safety logic local on Raspberry Pi 5; handle MQTT reconnects gracefully without blocking the control loop. |
| **Unexpected AWS billing / pay-as-you-go overruns** (#3) | Low | Low | Configure AWS Budgets & billing alarms and use strictly serverless Free-Tier-eligible services (IoT Core, Lambda, DynamoDB on-demand, S3, CloudFront). |
