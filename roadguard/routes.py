import sqlite3
import json
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from flask import Blueprint, abort, current_app, jsonify, render_template, url_for, request, Response
from urllib.request import Request as UrlRequest

main = Blueprint("main", __name__)

NAV_ITEMS = [
    ("Overview", "main.dashboard", None),
    ("Live monitoring", "main.section", "live-monitoring"),
    ("AI modules", "main.section", "ai-modules"),
    ("Sensors", "main.section", "sensors"),
    ("Risk estimate", "main.section", "risk"),
    ("Driver monitoring", "main.section", "driver-monitoring"),
    ("People & animals", "main.section", "people-animals"),
    ("Alerts", "main.section", "alerts"),
    ("Analytics", "main.section", "analytics"),
    ("Historical logs", "main.section", "logs"),
    ("Sign in", "main.section", "login"),
]

MODULES = [
    ("M1", "Low-visibility incident detection", "NOT IMPLEMENTED"),
    ("M2", "Night-time vehicle detection", "NOT TRAINED"),
    ("M3", "Accident risk estimation", "MODEL MISSING"),
    ("M4", "Driver drowsiness monitoring", "NOT IMPLEMENTED"),
    ("M5", "Privacy-preserving processing", "NOT ACTIVE"),
    ("M6", "People and animal detection", "NOT IMPLEMENTED"),
]

PAGES = {
    "live-monitoring": {
        "title": "Live road monitoring",
        "eyebrow": "ROAD CAMERA",
        "description": "A future local camera view will only be shown after privacy processing succeeds.",
        "notice": "Camera NOT CONNECTED. No image is being captured, transmitted, or stored.",
        "cards": [
            ("Road camera", "NOT CONNECTED", "No frames available."),
            ("Privacy filter", "NOT ACTIVE", "No preview is available without a verified privacy filter."),
            ("Vehicle detections", "NOT MEASURED", "Object detection is not running."),
            ("Danger zone", "NOT CONFIGURED", "No road-zone overlay has been set up."),
        ],
        "detail_heading": "Monitoring status",
        "details": [
            "Video preview is withheld while camera and privacy processing are unavailable.",
            "No vehicle, stopped-vehicle, pedestrian, or animal detections are claimed.",
        ],
    },
    "ai-modules": {
        "title": "AI modules",
        "eyebrow": "PROCESSING STATUS",
        "description": "Six planned modules share a common status-first interface. None is processing data yet.",
        "notice": "No trained ROADGUARD model or live detection is available in this phase.",
        "cards": [(code, name, status) for code, name, status in MODULES],
        "detail_heading": "Model integrity",
        "details": [
            "Training, evaluation, and inference will be reported only after execution on documented data.",
            "Rule-based development behavior will be labelled separately from trained-model output.",
        ],
    },
    "sensors": {
        "title": "Sensor monitoring",
        "eyebrow": "ESP32 CONNECTION",
        "description": "Live sensor values will appear here only after validated ESP32 messages are received.",
        "notice": "ESP32 NOT CONNECTED. All sensor values are NOT MEASURED.",
        "cards": [
            ("Fog / visibility sensor", "NOT CONNECTED", "No calibrated visibility measurement."),
            ("Ultrasonic sensor 1", "NOT CONNECTED", "Distance NOT MEASURED."),
            ("Ultrasonic sensor 2", "NOT CONNECTED", "Distance NOT MEASURED."),
            ("GPS", "NOT CONNECTED", "Location and speed NOT MEASURED."),
        ],
        "detail_heading": "Input status",
        "details": [
            "No sensor values are simulated or presented as real readings.",
            "Incoming values will require shape, range, units, timestamp, and freshness validation.",
        ],
    },
    "risk": {
        "title": "Accident risk estimate",
        "eyebrow": "RISK ENGINE",
        "description": "The intended estimate combines road conditions and validated module outputs; it is not a prediction guarantee.",
        "notice": "MODEL MISSING. Current risk is UNKNOWN; no probability or risk category is being estimated.",
        "cards": [
            ("Risk category", "UNKNOWN", "No current estimate."),
            ("Model", "NOT TRAINED", "No verified trained model is available."),
            ("Input features", "NOT MEASURED", "No live sensor or detection features."),
        ],
        "detail_heading": "Interpretation",
        "details": [
            "A future risk estimate will describe conditions, not guarantee that an accident will occur.",
            "Model probability will be distinguished from calibrated probability.",
        ],
    },
    "driver-monitoring": {
        "title": "Driver monitoring",
        "eyebrow": "DRIVER CAMERA",
        "description": "Drowsiness monitoring is planned without recognizing or tracking a driver's identity.",
        "notice": "Driver camera NOT CONNECTED. Driver state is UNKNOWN.",
        "cards": [
            ("Camera", "NOT CONNECTED", "No frames are being processed."),
            ("Driver state", "UNKNOWN", "No eye or head movement measurement."),
            ("Drowsiness model", "NOT IMPLEMENTED", "No KNN classifier or trained result."),
        ],
        "detail_heading": "Privacy",
        "details": [
            "No driver image is being captured or displayed.",
            "Facial recognition and individual identity tracking are out of scope.",
        ],
    },
    "people-animals": {
        "title": "People and animal detection",
        "eyebrow": "ROAD HAZARDS",
        "description": "The planned detector identifies object categories and road-zone hazards, never personal identities.",
        "notice": "Camera and object detector NOT CONNECTED. Hazard state is UNKNOWN.",
        "cards": [
            ("Object detector", "NOT IMPLEMENTED", "No people or animal detections."),
            ("Danger zone", "NOT CONFIGURED", "No zone geometry is active."),
            ("Amber warning", "DISABLED", "Hardware output is disabled."),
        ],
        "detail_heading": "Detection status",
        "details": [
            "No people, animal, or vehicle counts are available.",
            "Object-category detection will not identify individuals.",
        ],
    },
    "alerts": {
        "title": "Alert management",
        "eyebrow": "CENTRAL ALERT ENGINE",
        "description": "Alerts will be prioritized centrally so one module cannot silently clear another active danger.",
        "notice": "Alert engine NOT IMPLEMENTED. No physical alert output is enabled.",
        "cards": [
            ("Active alerts", "NO DATA", "No alert sources are connected."),
            ("Acknowledgement", "NOT AVAILABLE", "There are no stored alerts to acknowledge."),
            ("Physical outputs", "DISABLED", "LEDs, buzzer, and LCD are not connected."),
        ],
        "detail_heading": "Alert history",
        "details": ["No alert records are available in this foundation phase."],
    },
    "analytics": {
        "title": "Analytics and reports",
        "eyebrow": "HISTORICAL DATA",
        "description": "Compare recorded sensor/API history with clearly labelled demo trends. Public weather is fetched only for a city you enter.",
        "notice": "Recorded telemetry, synthetic simulation, and public weather are shown separately; none is an accident prediction.",
        "cards": [
            ("Incident totals", "NO DATA", "No event records."),
            ("Risk distribution", "NO DATA", "No risk estimates."),
            ("Sensor history", "NO DATA", "No sensor readings."),
            ("CSV export", "NOT AVAILABLE", "Export requires stored records."),
        ],
        "detail_heading": "Reporting",
        "details": [
            "Recorded readings are from the validated API database and are not independently verified as physical hardware.",
            "Demo history is generated from one shared simulation state. Weather is sourced live from Open-Meteo after a city search.",
        ],
    },
    "logs": {
        "title": "Historical logs",
        "eyebrow": "EVENT RECORDS",
        "description": "Anonymous event metadata will be searchable after persistence is implemented.",
        "notice": "NO RECORDS. Events are not yet being collected or stored.",
        "cards": [
            ("Stored events", "NO DATA", "No event history."),
            ("Module filter", "NOT AVAILABLE", "No module events to filter."),
            ("Date filter", "NOT AVAILABLE", "No timestamps are stored."),
        ],
        "detail_heading": "Privacy",
        "details": ["The intended default is anonymous event metadata rather than camera images."],
    },
    "login": {
        "title": "Sign in",
        "eyebrow": "AUTHENTICATION",
        "description": "Operator authentication and protected pages are planned for the backend phase.",
        "notice": "AUTHENTICATION NOT IMPLEMENTED. This page does not accept or store credentials.",
        "cards": [
            ("Account sign-in", "NOT AVAILABLE", "Authentication is planned for Phase 3."),
            ("Account registration", "NOT AVAILABLE", "No accounts can be created."),
        ],
        "detail_heading": "Account safety",
        "details": ["No password fields or credential storage are active in this frontend phase."],
    },
}


@main.app_context_processor
def inject_navigation():
    navigation = []
    for label, endpoint, slug in NAV_ITEMS:
        href = url_for(endpoint, **({"slug": slug} if slug else {}))
        navigation.append({"label": label, "href": href})
    return {"navigation": navigation}


@main.get("/")
def landing():
    return render_template("landing.html", modules=MODULES)


@main.get("/dashboard")
def dashboard():
    return render_template("dashboard.html", modules=MODULES)


@main.get("/health")
def health():
    connection = sqlite3.connect(current_app.config["DATABASE_PATH"])
    try:
        connection.execute("SELECT 1")
    finally:
        connection.close()
    return jsonify(status="ok", database="connected")


@main.get("/api/backend/<path:api_path>")
def backend_proxy(api_path):
    base_url = current_app.config["API_BASE_URL"].rstrip("/")
    try:
        with urlopen(f"{base_url}/{api_path}", timeout=2) as response:
            payload = json.loads(response.read().decode("utf-8"))
            status_code = response.status
    except HTTPError as error:
        try:
            return jsonify(json.loads(error.read().decode("utf-8"))), error.code
        except (UnicodeDecodeError, json.JSONDecodeError):
            return jsonify(status="error", detail="FastAPI request failed"), error.code
    except (URLError, TimeoutError):
        return jsonify(status="error", detail="FastAPI backend unavailable"), 503
    return jsonify(payload), status_code


@main.get("/api/roadguard/status")
def roadguard_status():
    base_url = current_app.config["API_BASE_URL"].rstrip("/")
    queries = {
        "health": "/health",
        "modules": "/api/modules",
        "risk": "/api/risk/latest",
        "devices": "/api/devices",
        "alerts": "/api/alerts",
        "analytics": "/api/analytics",
    }
    output = {}
    for name, path in queries.items():
        try:
            with urlopen(f"{base_url}{path}", timeout=2) as response:
                output[name] = json.loads(response.read().decode("utf-8"))
        except (URLError, TimeoutError):
            output[name] = {"status": "unavailable"}
    return jsonify(output)


@main.route("/api/laptop/<path:api_path>", methods=["GET", "POST"])
def laptop_api_proxy(api_path):
    base_url = current_app.config["API_BASE_URL"].rstrip("/")
    url = f"{base_url}/api/{api_path}"
    if request.query_string:
        url = f"{url}?{request.query_string.decode('ascii')}"
    try:
        if request.method == "POST":
            body = request.get_data(cache=True)
            if not body:
                body = json.dumps({}).encode("utf-8")
            upstream = UrlRequest(
                url,
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
        else:
            upstream = UrlRequest(url, method="GET")
        with urlopen(upstream, timeout=8) as response:
            content_type = response.headers.get("Content-Type", "application/json")
            payload = response.read()
            status_code = response.status
    except HTTPError as error:
        content_type = error.headers.get("Content-Type", "application/json")
        payload = error.read()
        status_code = error.code
    except (URLError, TimeoutError):
        return jsonify(status="error", detail="FastAPI backend unavailable"), 503
    if content_type.startswith("image/"):
        return Response(payload, status=status_code, content_type=content_type)
    try:
        return jsonify(json.loads(payload.decode("utf-8"))), status_code
    except (UnicodeDecodeError, json.JSONDecodeError):
        return Response(payload, status=status_code, content_type=content_type)


@main.get("/<slug>")
def section(slug):
    page = PAGES.get(slug)
    if page is None:
        abort(404)
    return render_template("section.html", page=page, slug=slug)
