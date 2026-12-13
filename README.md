# ROADGUARD AI

Local-first road safety monitoring project, developed in phases for Windows simulation and Raspberry Pi 5 deployment.

## Current status: integrated local DEMO MODE

The Flask dashboard and FastAPI backend provide a shared, clearly labelled demo state for simulated sensors, driver status, risk scoring, road users, alerts, and event history. Driver monitoring uses the local webcam only after an explicit start action; its preview is blurred except for eye regions, and missing/multiple faces fail closed to a fully blurred preview. Validated ESP32 sensor ingestion and local drowsiness processing are available, but physical hardware, model accuracy, and production authentication remain unverified.

The landing page, dashboard, live monitoring, AI modules, sensor monitoring, risk estimate, driver monitoring, people and animal detection, alerts, analytics, historical logs, and sign-in placeholder are available. No cameras, ESP32, sensors, trained ROADGUARD models, authentication, or hardware outputs are connected or claimed to be working. Dashboard statuses are explicit development states, not measurements.

## Run locally on Windows

From the project directory in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m roadguard
```

The separate FastAPI backend is available on port 8001:

```powershell
python -m backend.main
```

Open <http://127.0.0.1:8001/health>. API documentation is available at
<http://127.0.0.1:8001/docs>.

Open <http://127.0.0.1:5000/dashboard>. Start the shared fictional data stream with **Start Simulation**; module pages have their own start/pause/resume/reset controls. The Driver Monitoring page asks for an explicit camera start and only serves an eyes-only filtered preview.

To run the tests:

```powershell
python -m pytest backend/tests tests -q
python -m unittest discover -s tests -v
```

`ROADGUARD_DEBUG` defaults to false. Keep debug mode disabled outside local development and set a unique `ROADGUARD_SECRET_KEY` before deployment. `ROADGUARD_DATABASE_PATH` can be set to change the SQLite file path.

## Project phases

1. **Foundation:** Flask factory, configuration, SQLite setup, base template, health check, and startup tests.
2. **Frontend:** responsive pages, navigation, and local demo controls.
3. **Backend and database:** SQLite, authentication API, and validated sensor endpoints.
4. **Simulation and real time (current):** shared generated state and dashboard updates.
5. **Hardware:** ESP32 firmware, Raspberry Pi integration, wiring, and safe outputs.
6. **AI/ML:** separately testable modules, documented datasets, and explicit model status.
7. **Risk and alerts:** centralized evidence fusion and alert priority.
8. **Analytics:** historical filters and CSV reporting.
9. **Integration:** end-to-end testing on simulation and available hardware.

## Existing Django prototype

The earlier prototype remains available separately with:

```powershell
python manage.py runserver
```

It uses the original Django settings and database, with a ROADGUARD-branded admin login and operations overview at `/admin/`. The authenticated overview shows available data-management links and honest disconnected/not-trained states. Create an administrator with `python manage.py createsuperuser`; no default credentials are provided. The ROADGUARD Flask app uses `python -m roadguard` and defaults to port 5000. Avoid running two development servers on the same port.

## Hardware and model limitations

Hardware operation requires the specified Raspberry Pi 5, ESP32, cameras, and sensors; hardware is not required for the current phase. Windows Security on some systems may block native scientific Python extension modules. Model training and inference are not part of this phase and must not be represented as available until the environment, model, and data have been verified.
