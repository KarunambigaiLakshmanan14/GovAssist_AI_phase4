import os
import uuid
from datetime import datetime, timezone
from flask import Blueprint, jsonify, request

payment_bp = Blueprint("payment_bp", __name__)


def _has_real_keys():
    key_id = os.getenv("RAZORPAY_KEY_ID", "").strip()
    key_secret = os.getenv("RAZORPAY_KEY_SECRET", "").strip()
    return bool(key_id and key_secret)


@payment_bp.route("/api/test-payment/create-order", methods=["POST"])
def create_test_order():
    data = request.get_json(silent=True) or {}
    amount_inr = float(data.get("amount_inr", 10090))
    amount_paise = max(int(round(amount_inr * 100)), 100)

    order_id = f"order_test_{uuid.uuid4().hex[:12]}"
    return jsonify({
        "mode": "razorpay_test" if _has_real_keys() else "simulated_test",
        "order_id": order_id,
        "amount": amount_paise,
        "amount_inr": round(amount_paise / 100, 2),
        "currency": "INR",
        "brand": "GovAssist AI"
    })


@payment_bp.route("/api/test-payment/verify", methods=["POST"])
def verify_test_payment():
    data = request.get_json(silent=True) or {}
    order_id = data.get("order_id", "")
    method = data.get("method", "Test UPI / Card")
    if not order_id:
        return jsonify({"verified": False, "error": "Missing order_id"}), 400

    payment_id = f"pay_test_{uuid.uuid4().hex[:12]}"
    return jsonify({
        "verified": True,
        "status": "TEST_PAID",
        "order_id": order_id,
        "payment_id": payment_id,
        "method": method,
        "paid_at": datetime.now(timezone.utc).isoformat()
    })