from flask import Flask, render_template, request, jsonify
import requests
import json
from datetime import datetime
import uuid

app = Flask(__name__)

# Lambda API URLs
ADMIN_SERVICE_URL = "https://9b1ckmr1rg.execute-api.ap-south-1.amazonaws.com/production/loyaltyAdminService"
LOYALTY_PROGRAM_URL = "https://9b1ckmr1rg.execute-api.ap-south-1.amazonaws.com/production/loyaltyProgram"

# ==========================================
# Helper Functions (NO ENCRYPTION)
# ==========================================
def call_admin_api(action, data):
    """Call admin service API (plain JSON)"""
    try:
        payload = {"action": action, **data}
        print('payload for admin : ',payload)
        response = requests.post(
            ADMIN_SERVICE_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        print('response from admin : ',response)
        print('\n\nresponse json from admin : ',response.json())

        return response.json()
    except Exception as e:
        return {"status": "error", "message": str(e)}

def call_loyalty_program(transaction_data):
    """Call loyalty program API"""
    print('payload transaction_data',transaction_data)
    try:
        response = requests.post(
            LOYALTY_PROGRAM_URL,
            json=transaction_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        print('response from cloyalty program : ',response)
        print('\n\nresponse json from cloyalty program : ',response.json())
        return response.json()
    except Exception as e:
        return {"status": "error", "message": str(e)}

# ==========================================
# Routes (UI)
# ==========================================
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/rules')
def rules_page():
    return render_template('rules.html')

@app.route('/transactions')
def transactions_page():
    return render_template('transactions.html')

@app.route('/points')
def points_page():
    return render_template('points.html')

@app.route('/campaigns')
def campaigns_page():
    return render_template('campaigns.html')

@app.route('/analytics')
def analytics_page():
    return render_template('analytics.html')

# ==========================================
# API Endpoints - Rules
# ==========================================
@app.route('/api/rules/list', methods=['GET'])
def list_rules():
    return jsonify(call_admin_api("list_rules", {}))

@app.route('/api/rules/create', methods=['POST'])
def create_rule():
    return jsonify(call_admin_api("create_rule", request.json))

@app.route('/api/rules/toggle', methods=['POST'])
def toggle_rule():
    data = request.json
    return jsonify(call_admin_api("toggle_rule", {"rule_id": data.get("rule_id")}))

@app.route('/api/rules/delete', methods=['POST'])
def delete_rule():
    data = request.json
    return jsonify(call_admin_api("delete_rule", {"rule_id": data.get("rule_id")}))

# ==========================================
# API Endpoints - Transactions
# ==========================================
@app.route('/api/transaction/process', methods=['POST'])
def process_transaction():
    data = request.json

    transaction = {
        "transaction": {
            "_id": str(uuid.uuid4()),
            "user_id": data.get("user_id"),
            "amount": float(data.get("amount"))
        },
        "idempotency_key": str(uuid.uuid4())
    }

    return jsonify(call_loyalty_program(transaction))

# ==========================================
# API Endpoints - Points
# ==========================================
@app.route('/api/points/add', methods=['POST'])
def add_points():
    data = request.json
    return jsonify(call_admin_api("add_points", {
        "user_id": data.get("user_id"),
        "points": int(data.get("points")),
        "validity_days": data.get("validity_days", 365)
    }))

@app.route('/api/points/redeem', methods=['POST'])
def redeem_points():
    data = request.json
    return jsonify(call_admin_api("redeem_points", {
        "user_id": data.get("user_id"),
        "points": int(data.get("points"))
    }))

# ==========================================
# API Endpoints - Campaigns
# ==========================================
@app.route('/api/campaigns/create', methods=['POST'])
def create_campaign():
    data = request.json
    return jsonify(call_admin_api("create_campaign", {
        "name": data.get("name"),
        "value": float(data.get("value")),
        "expiry_days": int(data.get("expiry_days", 30)),
        "points_required": int(data.get("points_required", 0))
    }))

@app.route('/api/campaigns/generate-vouchers', methods=['POST'])
def generate_vouchers():
    data = request.json
    return jsonify(call_admin_api("generate_bulk_vouchers", {
        "campaign_id": data.get("campaign_id"),
        "count": int(data.get("count", 10))
    }))

@app.route('/api/vouchers/list', methods=['GET'])
def list_vouchers():
    return jsonify(call_admin_api("list_vouchers", {}))

# ==========================================
# API Endpoints - Analytics
# ==========================================
@app.route('/api/analytics/reward-stats', methods=['GET'])
def reward_stats():
    return jsonify(call_admin_api("reward_stats", {}))

@app.route('/api/analytics/top-users', methods=['GET'])
def top_users():
    limit = request.args.get('limit', 10)
    return jsonify(call_admin_api("top_users", {"limit": int(limit)}))

@app.route('/api/analytics/user-rewards', methods=['GET'])
def user_rewards():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"status": "error", "message": "user_id is required"}), 400

    return jsonify(call_admin_api("user_rewards", {"user_id": user_id}))

# ==========================================
# Run Flask App
# ==========================================
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
