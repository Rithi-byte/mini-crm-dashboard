from __future__ import annotations

import hashlib
import json
import uuid
from pathlib import Path

from flask import Flask, redirect, render_template, request, session, url_for


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "crm.json"

app = Flask(__name__)
app.secret_key = "mini-crm-sidewave-secret"
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0


STAGES = ["Lead", "Qualified", "Proposal", "Negotiation", "Won"]
SEED_DEALS = [
    {"id": "d1", "company": "Aurora Retail", "contact": "Priya N", "stage": "Negotiation", "value": 68000, "next": "2026-05-12", "priority": "High", "note": "Needs custom dashboard demo."},
    {"id": "d2", "company": "MetroCare Clinics", "contact": "Arun K", "stage": "Proposal", "value": 42000, "next": "2026-05-15", "priority": "Medium", "note": "Send pricing comparison."},
    {"id": "d3", "company": "BluePeak Logistics", "contact": "Nisha R", "stage": "Qualified", "value": 25000, "next": "2026-05-09", "priority": "Low", "note": "Discovery call completed."},
    {"id": "d4", "company": "EduSpark", "contact": "Meera S", "stage": "Lead", "value": 17000, "next": "2026-05-18", "priority": "Medium", "note": "Interested in student CRM."},
]


@app.after_request
def no_cache(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


def default_store() -> dict:
    return {"users": {}, "deals": {}}


def load_store() -> dict:
    if not DATA_FILE.exists():
        return default_store()
    store = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    store.setdefault("users", {})
    store.setdefault("deals", {})
    return store


def save_store(store: dict) -> None:
    DATA_FILE.parent.mkdir(exist_ok=True)
    DATA_FILE.write_text(json.dumps(store, indent=2), encoding="utf-8")


def password_hash(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def current_user() -> dict | None:
    user_id = session.get("user_id")
    if not user_id:
        return None
    return load_store()["users"].get(user_id)


def user_deals(user_id: str) -> list[dict]:
    store = load_store()
    if user_id not in store["deals"]:
        store["deals"][user_id] = json.loads(json.dumps(SEED_DEALS))
        save_store(store)
    return store["deals"][user_id]


def save_user_deals(user_id: str, deals: list[dict]) -> None:
    store = load_store()
    store["deals"][user_id] = deals
    save_store(store)


def stage_counts(deals: list[dict]) -> dict:
    return {stage: sum(1 for deal in deals if deal["stage"] == stage) for stage in STAGES}


@app.route("/", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(url_for("dashboard"))
    mode = request.form.get("mode") or request.args.get("mode", "login")
    message = ""
    if request.method == "POST":
        store = load_store()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        name = request.form.get("name", "").strip()
        if not email or not password:
            message = "Email and password are required."
        elif mode == "register":
            if not name:
                message = "Name is required."
            elif any(user["email"] == email for user in store["users"].values()):
                message = "That account already exists."
            else:
                user_id = uuid.uuid4().hex
                store["users"][user_id] = {"id": user_id, "name": name, "email": email, "password_hash": password_hash(password)}
                store["deals"][user_id] = json.loads(json.dumps(SEED_DEALS))
                save_store(store)
                session["user_id"] = user_id
                return redirect(url_for("dashboard"))
        else:
            user = next((item for item in store["users"].values() if item["email"] == email), None)
            if not user or user["password_hash"] != password_hash(password):
                message = "Account not found. Create one first."
            else:
                session["user_id"] = user["id"]
                return redirect(url_for("dashboard"))
    return render_template("login.html", mode=mode, message=message, stages=STAGES)


@app.route("/dashboard")
def dashboard():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    deals = user_deals(user["id"])
    counts = stage_counts(deals)
    pipeline_value = sum(int(deal["value"]) for deal in deals)
    won_value = sum(int(deal["value"]) for deal in deals if deal["stage"] == "Won")
    hot = sum(1 for deal in deals if deal["priority"] == "High")
    return render_template("dashboard.html", user=user, deals=deals, counts=counts, stages=STAGES, pipeline_value=pipeline_value, won_value=won_value, hot=hot)


@app.route("/deal/add", methods=["POST"])
def add_deal():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    deals = user_deals(user["id"])
    deals.insert(0, {
        "id": uuid.uuid4().hex,
        "company": request.form.get("company", "New Account").strip(),
        "contact": request.form.get("contact", "Unknown").strip(),
        "stage": request.form.get("stage", "Lead"),
        "value": int(request.form.get("value", "10000") or 10000),
        "next": request.form.get("next", "2026-05-15"),
        "priority": request.form.get("priority", "Medium"),
        "note": request.form.get("note", "Follow up with client.").strip(),
    })
    save_user_deals(user["id"], deals)
    return redirect(url_for("dashboard") + "#deals")


@app.route("/deal/<deal_id>/<action>", methods=["POST"])
def deal_action(deal_id: str, action: str):
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    deals = user_deals(user["id"])
    for deal in deals:
        if deal["id"] != deal_id:
            continue
        if action == "advance":
            deal["stage"] = STAGES[min(len(STAGES) - 1, STAGES.index(deal["stage"]) + 1)]
        elif action == "reset":
            deal["stage"] = "Lead"
        elif action == "delete":
            deals = [item for item in deals if item["id"] != deal_id]
        break
    save_user_deals(user["id"], deals)
    return redirect(url_for("dashboard") + "#deals")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True, port=5191)
