import json
import logging
import os
import uuid
from datetime import datetime, timezone
from flask import Flask, request, jsonify

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)

REPORT_DIR = "incidents"
os.makedirs(REPORT_DIR, exist_ok=True)


@app.get("/health")
def health():
    return jsonify({"status": "healthy"})


@app.post("/webhook")
def webhook():
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid payload"}), 400

    reports = []

    for alert in payload.get("alerts", []):

        if alert.get("status") != "firing":
            continue

        labels = alert.get("labels", {})

        if labels.get("alertname") != "SentinelOpsHighErrorRate":
            continue

        incident = {
            "incident_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "alert": labels.get("alertname"),
            "severity": labels.get("severity"),
            "status": "detected",
            "diagnostics": alert.get("annotations", {}),
            "recommended_action": "Investigate application errors and abort unhealthy rollout"
        }

        filename = os.path.join(
            REPORT_DIR,
            incident["incident_id"] + ".json"
        )

        with open(filename, "w") as file:
            json.dump(incident, file, indent=4)

        logging.info(json.dumps(incident))
        reports.append(incident)

    return jsonify({
        "status": "processed",
        "incidents": reports
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)