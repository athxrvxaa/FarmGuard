"""
Firebase Cloud Functions backend for FarmGuard AI.
Handles scan history sync, analytics, and push notifications.
Deploy with: firebase deploy --only functions
"""

# Note: These are Python Cloud Functions (2nd gen)
# Install: pip install firebase-functions firebase-admin

import json
from firebase_functions import https_fn, firestore_fn, options
from firebase_admin import initialize_app, firestore, messaging
from datetime import datetime

initialize_app()


@https_fn.on_request(
    cors=options.CorsOptions(cors_origins="*", cors_methods=["POST"]),
    memory=options.MemoryOption.MB_512,
)
def save_scan(req: https_fn.Request) -> https_fn.Response:
    """
    Save a disease detection scan result to Firestore.
    POST /save_scan
    Body: { userId, diseaseClass, confidence, severity, cropType, timestamp }
    """
    if req.method != "POST":
        return https_fn.Response("Method not allowed", status=405)

    data = req.get_json()
    if not data:
        return https_fn.Response("Invalid JSON", status=400)

    required = ["userId", "diseaseClass", "confidence", "severity"]
    for field in required:
        if field not in data:
            return https_fn.Response(f"Missing field: {field}", status=400)

    db = firestore.client()
    scan_ref = db.collection("scans").document()
    scan_data = {
        "userId": data["userId"],
        "diseaseClass": data["diseaseClass"],
        "confidence": data["confidence"],
        "severity": data["severity"],
        "cropType": data.get("cropType", "Unknown"),
        "latitude": data.get("latitude"),
        "longitude": data.get("longitude"),
        "timestamp": firestore.SERVER_TIMESTAMP,
        "synced": True,
    }
    scan_ref.set(scan_data)

    # Update user stats
    user_ref = db.collection("users").document(data["userId"])
    user_ref.set({
        "totalScans": firestore.Increment(1),
        "lastScan": firestore.SERVER_TIMESTAMP,
        f"diseaseCount.{data['diseaseClass']}": firestore.Increment(1),
    }, merge=True)

    return https_fn.Response(
        json.dumps({"success": True, "scanId": scan_ref.id}),
        content_type="application/json",
    )


@https_fn.on_request(
    cors=options.CorsOptions(cors_origins="*", cors_methods=["GET"]),
)
def get_user_scans(req: https_fn.Request) -> https_fn.Response:
    """
    Get scan history for a user.
    GET /get_user_scans?userId=xxx&limit=20
    """
    user_id = req.args.get("userId")
    limit = int(req.args.get("limit", 20))

    if not user_id:
        return https_fn.Response("Missing userId", status=400)

    db = firestore.client()
    scans = (
        db.collection("scans")
        .where("userId", "==", user_id)
        .order_by("timestamp", direction=firestore.Query.DESCENDING)
        .limit(limit)
        .stream()
    )

    results = []
    for scan in scans:
        d = scan.to_dict()
        d["id"] = scan.id
        if "timestamp" in d and d["timestamp"]:
            d["timestamp"] = d["timestamp"].isoformat()
        results.append(d)

    return https_fn.Response(
        json.dumps({"scans": results}),
        content_type="application/json",
    )


@https_fn.on_request(
    cors=options.CorsOptions(cors_origins="*", cors_methods=["GET"]),
)
def get_regional_stats(req: https_fn.Request) -> https_fn.Response:
    """
    Get regional disease outbreak statistics.
    GET /get_regional_stats?region=Maharashtra
    Used for heatmap and outbreak prediction features.
    """
    region = req.args.get("region", "all")
    db = firestore.client()

    query = db.collection("scans").where("severity", "in", ["Moderate", "Severe"])
    if region != "all":
        query = query.where("region", "==", region)

    scans = query.limit(500).stream()

    disease_counts = {}
    locations = []

    for scan in scans:
        d = scan.to_dict()
        disease = d.get("diseaseClass", "unknown")
        disease_counts[disease] = disease_counts.get(disease, 0) + 1
        if d.get("latitude") and d.get("longitude"):
            locations.append({
                "lat": d["latitude"],
                "lng": d["longitude"],
                "disease": disease,
                "severity": d.get("severity"),
            })

    return https_fn.Response(
        json.dumps({
            "region": region,
            "diseaseCounts": disease_counts,
            "hotspots": locations,
        }),
        content_type="application/json",
    )


@firestore_fn.on_document_created(document="scans/{scanId}")
def on_scan_created(event: firestore_fn.Event) -> None:
    """
    Triggered when a new scan is saved.
    Sends push notification if severe disease detected.
    """
    scan_data = event.data.to_dict()
    if scan_data.get("severity") != "Severe":
        return

    user_id = scan_data.get("userId")
    if not user_id:
        return

    db = firestore.client()
    user_doc = db.collection("users").document(user_id).get()
    if not user_doc.exists:
        return

    user_data = user_doc.to_dict()
    fcm_token = user_data.get("fcmToken")
    if not fcm_token:
        return

    disease_class = scan_data.get("diseaseClass", "Unknown Disease")
    disease_name = disease_class.split("___")[-1].replace("_", " ")

    message = messaging.Message(
        notification=messaging.Notification(
            title="⚠️ Severe Disease Detected",
            body=f"{disease_name} detected in your crop. Immediate action recommended.",
        ),
        data={
            "scanId": event.params["scanId"],
            "diseaseClass": disease_class,
            "severity": "Severe",
        },
        token=fcm_token,
    )

    messaging.send(message)
