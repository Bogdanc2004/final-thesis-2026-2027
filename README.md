# Smart IoT Irrigation and Nutrient Dosing System Using Computer Vision and Machine Learning

> **Bachelor's Degree Final Thesis (2026–2027)**  
> *Politehnica University of Timișoara*  
> *Faculty of Automation and Computers — Department of Computers and Information Technology*

| | |
| :--- | :--- |
| **Author** | Comșa Bogdan-Gabriel |
| **Thesis Advisor** | Conf. dr. ing. Răzvan Bogdan |

---

## Overview

The goal of this thesis (**Planterra**) is to build an autonomous Edge IoT system that reduces water consumption and automates liquid nutrient dosing for indoor potted plants. Apartment residents often lack space for greenhouses, forget to water regularly, or need reliable plant care while away from home without relying on someone else. Most standard irrigation systems only use fixed timers or basic soil moisture thresholds, ignoring the plant's species, microclimate, and visual health.

This project combines real-time indoor sensing (capacitive soil moisture and photoresistor via **ADS1115**, plus **DHT11/DHT22** temperature and humidity) with **Computer Vision** on a **Raspberry Pi 5 (8 GB)**. By analyzing leaf images alongside sensor telemetry, the system detects signs of dehydration, possible leaf diseases, nutrient deficiency, or excess nutrients (over-fertilization), and independently controls two separate 6V relay pump circuits (clean water vs. liquid nutrients).

## Main Objectives

1. **Automated Plant Health & Nutrient Diagnostics:** Deploy a lightweight **MobileNetV2** CNN (with FP32/INT8 edge profiling) on Raspberry Pi 5 to recognize plant condition, possible leaf diseases, nutrient deficiencies, and over-fertilization symptoms.
2. **Multimodal Water & Nutrient Control:** Fuse visual CV predictions with calibrated soil moisture, ambient light, temperature, and humidity readings using a **Random Forest** classifier and safety lockouts to independently actuate the **6V water pump** and **6V nutrient dosing pump** circuits.
3. **Edge Autonomy & AWS Cloud Dashboard:** Run sensing, inference, and fail-safe actuation locally on Raspberry Pi 5 for full offline autonomy during Wi-Fi outages, while publishing MQTT/TLS telemetry to **AWS Cloud** (IoT Core, DynamoDB, Lambda, API Gateway, S3, CloudFront) visualized in a read-only responsive **React + Vite** dashboard (**Radix UI**, **Tailwind CSS**, **i18next**).

## Project Structure

```text
final-thesis-2026-2027/
├── docs/                          # Thesis documentation & research notes
│   ├── project.md                 # Project specification and scope
│   ├── literature.md              # Literature review and related work
│   ├── technical-requirements.md  # Functional & non-functional requirements
│   ├── arhitecture.md             # Overall system architecture
│   ├── arhitecture-decision.md    # Architecture decision records
│   ├── evaluation.md              # Evaluation metrics & testing plan
│   └── biweekly-plan.md           # Biweekly milestones and progress plan
├── devops/                        # Deployment & cloud setup guides
│   ├── aws-config.md              # AWS IoT Core & cloud configuration
│   ├── infrastructure.md          # Infrastructure overview
│   └── quick-setup.md             # Quick setup instructions
├── src/                           # Application source code (Edge, ML/CV, Cloud)
├── tests/                         # Unit and integration tests
├── results/                       # Experimental results, metrics, and figures
└── README.md
```

## Documentation

| Document | Description |
| :--- | :--- |
| [Project Overview](docs/project.md) | Thesis scope, problem statement, and project details |
| [Literature Review](docs/literature.md) | Comparative review of smart irrigation, Edge IoT, Cloud, and CV/ML studies |
| [Technical Requirements](docs/technical-requirements.md) | Hardware, software, and system requirements |
| [System Architecture](docs/arhitecture.md) | High-level Edge, ML/Computer Vision, and Cloud architecture |
| [Architecture Decisions](docs/arhitecture-decision.md) | Justification for key hardware, software, and cloud choices |
| [Evaluation](docs/evaluation.md) | Metrics, validation methodology, and test benchmarks |
| [Biweekly Plan](docs/biweekly-plan.md) | Development roadmap and biweekly milestones |

## Current Status (December 2026)

| Area | Status | Notes |
| :--- | :--- | :--- |
| **Project Setup & Structure** | Completed | Repository layout (`docs/`, `devops/`, `src/`, `tests/`, `results/`) and `.gitignore` configured. |
| **Literature Review** | Completed (10/10) | 10 peer-reviewed studies analyzed in [docs/literature.md](docs/literature.md) covering CV irrigation, Edge vs. Cloud IoT, AWS vs. Azure/GCP, capacitive sensor calibration, MobileNetV2/CNN disease & nutrient detection, smart greenhouse multimodal fusion, MobileNetV2 PTQ, and INT8 embedded inference profiling. |
| **Project Specification & Evaluation Plan** | Completed | Scope, objectives, hardware/software stack, risks, and evaluation methodology (Latency, Confusion Matrix, Precision, Recall, F1-Score, MCC, Raspberry Pi 5 consumption, White-Box & Black-Box test plan) documented in [docs/project.md](docs/project.md), [docs/evaluation.md](docs/evaluation.md), and [docs/biweekly-plan.md](docs/biweekly-plan.md). |
| **Raspberry Pi Edge Software (Phase 1)** | Completed (`Implementation` branch) | Core edge service refactored into modular components (`config.py`, `sensors.py`, `actuator.py`, `decision.py`, `telemetry.py`, `main.py`) with DHT11 IIO retries, ADS1115 soil moisture reading, fail-safe pump control (`SIGINT`/`SIGTERM`), offline-resilient AWS IoT MQTT telemetry, `requirements.txt`, `.env.example`, and `Makefile`. |
| **Architecture & DevOps Docs** | Planned | Technical requirements ([docs/technical-requirements.md](docs/technical-requirements.md)), system architecture ([docs/arhitecture.md](docs/arhitecture.md)), ADRs ([docs/arhitecture-decision.md](docs/arhitecture-decision.md)), and `devops/` guides (`aws-config.md`, `infrastructure.md`, `quick-setup.md`) to be completed. |
| **ML & Computer Vision Integration** | Planned | Random Forest multimodal fusion, MobileNetV2 (FP32/INT8) disease/deficiency/over-fertilization detection, photoresistor (LDR) integration on ADS1115, and second separate 6V relay circuit for nutrient dosing. |
| **Cloud Dashboard & Testing** | Planned | AWS pipeline (IoT Core, DynamoDB, Lambda, API Gateway, S3, CloudFront), responsive React + Vite dashboard (Radix UI, Tailwind CSS, i18next), automated tests (`tests/`), and experimental benchmarks (`results/`). |


