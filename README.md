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

The goal of this thesis is to build a smart IoT system that reduces water consumption and automates liquid fertilizer dosing for plants. Most standard irrigation systems only use fixed timers or basic soil moisture thresholds, without taking into account what kind of plant they are watering or if the plant is actually healthy.

This project improves on a basic sensor prototype by combining soil and environment readings with Computer Vision. Instead of manually setting moisture limits for each pot, the system uses a camera/uploaded photos to automatically identify the plant species and check its leaves for signs of dehydration or nutrient deficiency.

## Main Objectives

1. **Automated Plant & Health Detection:** Use a pre-trained Convolutional Neural Network (CNN) to recognize the plant species and detect leaf health issues (such as yellowing leaves that require fertilizer).
2. **Smart Water and Fertilizer Control:** Combine the visual data with real-time sensor readings using a Random Forest model to decide exactly when to turn on the water pump or the nutrient dosing pump.
3. **Edge Autonomy & Cloud Telemetry:** Run the entire decision logic locally on a Raspberry Pi so the system operates autonomously even if the internet drops, while pushing telemetry data to a read-only AWS Cloud dashboard for real-time monitoring.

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
| **Literature Review** | In Progress (8/10) | 8 peer-reviewed studies analyzed in [docs/literature.md](docs/literature.md) covering CV irrigation, Edge vs. Cloud IoT, AWS vs. Azure/GCP, capacitive sensor calibration, MobileNetV2/CNN disease & nutrient detection, and smart greenhouse multimodal fusion. |
| **Raspberry Pi Edge Software (Phase 1)** | Completed (`Implementation` branch) | Core edge service refactored into modular components (`config.py`, `sensors.py`, `actuator.py`, `decision.py`, `telemetry.py`, `main.py`) with DHT11 IIO retries, ADS1115 soil moisture reading, fail-safe pump control (`SIGINT`/`SIGTERM`), offline-resilient AWS IoT MQTT telemetry, `requirements.txt`, `.env.example`, and `Makefile`. |
| **Architecture & DevOps Docs** | Planned | System architecture, ADRs, technical requirements, AWS setup, and evaluation plan to be filled in under `docs/` and `devops/`. |
| **ML & Computer Vision Integration** | Planned | Updated Random Forest and CNN (MobileNetV2) models to replace the temporary threshold rule in `decision.py`, plus nutrient dosing pump integration. |
| **Cloud Dashboard & Testing** | Planned | Read-only AWS telemetry dashboard, automated unit/integration tests (`tests/`), and experimental benchmarks (`results/`). |


