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
# Helper Functions
# ==========================================
def call_admin_api(action, data):
    """Call admin service API"""
    try:
        payload = {"action": action, **data}
        print(f'\n📤 Admin API Request ({action}):')
        print(json.dumps(payload, indent=2))
        
        response = requests.post(
            ADMIN_SERVICE_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        result = response.json()
        print(f'\n📥 Admin API Response ({action}):')
        print(json.dumps(result, indent=2))
        
        return result
    except Exception as e:
        print(f'\n❌ Admin API Error: {str(e)}')
        return {"status_code": 500, "message": str(e)}

def call_loyalty_program(transaction_data):
    """Call loyalty program API"""
    try:
        print(f'\n📤 Loyalty Program Request:')
        print(json.dumps(transaction_data, indent=2))
        
        response = requests.post(
            LOYALTY_PROGRAM_URL,
            json=transaction_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        print('response loyalty program',response)
        result = response.json()
        print(f'\n📥 Loyalty Program Response:')
        print(json.dumps(result, indent=2))
        
        return result
    except Exception as e:
        print(f'\n❌ Loyalty Program Error: {str(e)}')
        return {"status": "error", "message": str(e)}

# ==========================================
# Routes (UI Pages)
# ==========================================
@app.route('/')
def index():
    """Main dashboard"""
    return render_template('index.html')


@app.route('/testing')
def index_testing():
    """Testing dashboard"""
    return render_template('testing.html')

@app.route('/rules')
def rules_page():
    """Rules management page"""
    return render_template('rules.html')

@app.route('/transactions')
def transactions_page():
    """Transaction processing page"""
    return render_template('transactions.html')

@app.route('/points')
def points_page():
    """Points management page"""
    return render_template('points.html')

@app.route('/campaigns')
def campaigns_page():
    """Campaign management page"""
    return render_template('campaigns.html')

@app.route('/analytics')
def analytics_page():
    """Analytics page"""
    return render_template('analytics.html')

# ==========================================
# API Endpoints - Rules Management
# ==========================================
@app.route('/api/rules/list', methods=['GET'])
def list_rules():
    """List all rules"""
    result = call_admin_api("list_rules", {})
    return jsonify(result)

@app.route('/api/rules/create', methods=['POST'])
def create_rule():
    """Create new rule"""
    data = request.json
    result = call_admin_api("create_rule", data)
    return jsonify(result)

@app.route('/api/rules/update', methods=['POST'])
def update_rule():
    """Update existing rule"""
    data = request.json
    result = call_admin_api("update_rule", data)
    return jsonify(result)

@app.route('/api/rules/toggle', methods=['POST'])
def toggle_rule():
    """Toggle rule enabled/disabled"""
    data = request.json
    result = call_admin_api("toggle_rule", {"rule_id": data.get("rule_id")})
    return jsonify(result)

@app.route('/api/rules/delete', methods=['POST'])
def delete_rule():
    """Delete a rule"""
    data = request.json
    result = call_admin_api("delete_rule", {"rule_id": data.get("rule_id")})
    return jsonify(result)

# ==========================================
# API Endpoints - Transaction Processing
# ==========================================
@app.route('/api/transaction/process', methods=['POST'])
def process_transaction():
    """Process a transaction through loyalty program"""
    data = request.json
    
    transaction = {
        "transaction": {
            "_id": str(uuid.uuid4()),
            "user_id": data.get("user_id"),
            "amount": float(data.get("amount"))
        },
        "idempotency_key": str(uuid.uuid4())
    }
    
    result = call_loyalty_program(transaction)
    return jsonify(result)

# ==========================================
# API Endpoints - Points Management
# ==========================================
@app.route('/api/points/add', methods=['POST'])
def add_points():
    """Add points to user"""
    data = request.json
    result = call_admin_api("add_points", {
        "user_id": data.get("user_id"),
        "points": int(data.get("points")),
        "validity_days": data.get("validity_days", 365)
    })
    return jsonify(result)

@app.route('/api/points/redeem', methods=['POST'])
def redeem_points():
    """Redeem user points"""
    data = request.json
    result = call_admin_api("redeem_points", {
        "user_id": data.get("user_id"),
        "points": int(data.get("points"))
    })
    return jsonify(result)

@app.route('/api/points/expiry', methods=['POST'])
def run_expiry():
    """Run points expiry job"""
    result = call_admin_api("run_expiry", {})
    return jsonify(result)

# ==========================================
# API Endpoints - Campaign Management
# ==========================================
@app.route('/api/campaigns/create', methods=['POST'])
def create_campaign():
    """Create voucher campaign"""
    data = request.json
    result = call_admin_api("create_campaign", {
        "name": data.get("name"),
        "value": float(data.get("value")),
        "expiry_days": int(data.get("expiry_days", 30)),
        "points_required": int(data.get("points_required", 0))
    })
    return jsonify(result)

@app.route('/api/campaigns/generate-vouchers', methods=['POST'])
def generate_vouchers():
    """Generate bulk vouchers"""
    data = request.json
    result = call_admin_api("generate_bulk_vouchers", {
        "campaign_id": data.get("campaign_id"),
        "count": int(data.get("count", 10))
    })
    return jsonify(result)

@app.route('/api/vouchers/list', methods=['GET'])
def list_vouchers():
    """List vouchers with optional filters"""
    filters = {}
    if request.args.get('campaign_id'):
        filters['campaign_id'] = request.args.get('campaign_id')
    if request.args.get('status'):
        filters['status'] = request.args.get('status')
    if request.args.get('user_id'):
        filters['user_id'] = request.args.get('user_id')
    
    result = call_admin_api("list_vouchers", filters)
    return jsonify(result)

# ==========================================
# API Endpoints - Marketplace Vouchers
# ==========================================
@app.route('/api/marketplace/list', methods=['GET'])
def list_marketplace():
    """List marketplace vouchers"""
    filters = {}
    if request.args.get('merchant_id'):
        filters['merchant_id'] = request.args.get('merchant_id')
    if request.args.get('category'):
        filters['category'] = request.args.get('category')
    
    result = call_admin_api("market_list", filters)
    return jsonify(result)

@app.route('/api/marketplace/redeem', methods=['POST'])
def redeem_marketplace_voucher():
    """Redeem marketplace voucher"""
    data = request.json
    result = call_admin_api("market_redeem", {
        "user_id": data.get("user_id"),
        "voucher_id": data.get("voucher_id")
    })
    return jsonify(result)

# ==========================================
# API Endpoints - Analytics
# ==========================================
@app.route('/api/analytics/reward-stats', methods=['GET'])
def reward_stats():
    """Get reward statistics"""
    result = call_admin_api("reward_stats", {})
    return jsonify(result)

@app.route('/api/analytics/top-users', methods=['GET'])
def top_users():
    """Get top users by points"""
    limit = request.args.get('limit', 10)
    result = call_admin_api("top_users", {"limit": int(limit)})
    return jsonify(result)

@app.route('/api/analytics/user-rewards', methods=['GET'])
def user_rewards():
    """Get user reward history"""
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"status": "error", "message": "user_id is required"}), 400
    
    result = call_admin_api("user_rewards", {"user_id": user_id})
    return jsonify(result)

@app.route('/api/analytics/expired-today', methods=['GET'])
def expired_today():
    """Get expired points count for today"""
    result = call_admin_api("expired_today", {})
    return jsonify(result)

# ==========================================
# Testing & Demo Endpoints
# ==========================================
@app.route('/api/test/create-sample-rule', methods=['POST'])
def create_sample_rule():
    """Create a sample rule for testing"""
    rule_type = request.json.get('type', 'transaction_reward')
    
    sample_rules = {
        'transaction_reward': {
            "rule_name": "Basic Transaction Reward",
            "priority": 10,
            "conditions": {
                "min_amount": 100
            },
            "actions": {
                "type": "transaction_reward",
                "points_per_rupee": 0.1
            },
            "stop_processing": False
        },
        'high_value': {
            "rule_name": "High Value Bonus",
            "priority": 5,
            "conditions": {
                "min_amount": 5000
            },
            "actions": {
                "type": "high_value_purchase",
                "bonus_points": 500
            },
            "stop_processing": False
        },
        'weekly_bonus': {
            "rule_name": "Weekly Loyalty Bonus",
            "priority": 15,
            "conditions": {
                "min_transactions_in_week": 3
            },
            "actions": {
                "type": "weekly_bonus",
                "bonus_points": 100
            },
            "stop_processing": False
        },
        'voucher': {
            "rule_name": "Big Spender Voucher",
            "priority": 8,
            "conditions": {
                "min_amount": 10000
            },
            "actions": {
                "type": "voucher",
                "voucher_value": 1000,
                "expiry_days": 30
            },
            "stop_processing": False
        }
    }
    
    rule = sample_rules.get(rule_type, sample_rules['transaction_reward'])
    result = call_admin_api("create_rule", rule)
    return jsonify(result)

@app.route('/api/test/dummy-transactions', methods=['POST'])
def run_dummy_transactions():
    """Run multiple dummy transactions for testing"""
    user_id = request.json.get('user_id', 'test_user_001')
    count = request.json.get('count', 5)
    
    results = []
    amounts = [500, 1500, 3000, 6000, 12000]
    
    for i in range(min(count, len(amounts))):
        transaction = {
            "transaction": {
                "_id": str(uuid.uuid4()),
                "user_id": user_id,
                "amount": amounts[i]
            },
            "idempotency_key": str(uuid.uuid4())
        }
        
        result = call_loyalty_program(transaction)
        results.append({
            "amount": amounts[i],
            "result": result
        })
    
    return jsonify({
        "status": "success",
        "transactions_processed": len(results),
        "results": results
    })

@app.route('/api/test/setup-demo', methods=['POST'])
def setup_demo():
    """Setup complete demo environment with rules and test data"""
    results = {
        "rules_created": [],
        "test_users": [],
        "transactions": []
    }
    
    # Create sample rules
    sample_rules = [
        {
            "rule_name": "Basic Points",
            "priority": 10,
            "conditions": {"min_amount": 100},
            "actions": {"type": "transaction_reward", "points_per_rupee": 0.1}
        },
        {
            "rule_name": "VIP Bonus",
            "priority": 5,
            "conditions": {"min_amount": 5000},
            "actions": {"type": "high_value_purchase", "bonus_points": 500}
        }
    ]
    
    for rule in sample_rules:
        rule_result = call_admin_api("create_rule", rule)
        results["rules_created"].append(rule_result)
    
    # Add points to test users
    test_users = ["demo_user_1", "demo_user_2", "demo_user_3"]
    for user in test_users:
        points_result = call_admin_api("add_points", {
            "user_id": user,
            "points": 100,
            "validity_days": 365
        })
        results["test_users"].append({
            "user_id": user,
            "result": points_result
        })
    
    # Process test transactions
    for i, user in enumerate(test_users):
        amount = 1000 * (i + 1)
        transaction = {
            "transaction": {
                "_id": str(uuid.uuid4()),
                "user_id": user,
                "amount": amount
            },
            "idempotency_key": str(uuid.uuid4())
        }
        
        txn_result = call_loyalty_program(transaction)
        results["transactions"].append({
            "user_id": user,
            "amount": amount,
            "result": txn_result
        })
    
    return jsonify(results)



@app.route('/api/test/clear-data', methods=['POST'])
def clear_test_data():
    """Clear all test data from database"""
    try:
        # Note: This connects directly to MongoDB from Flask
        # In production, you'd call an admin API endpoint instead
        
        result = {
            "points_ledger_deleted": 0,
            "transactions_deleted": 0,
            "reward_logs_deleted": 0,
            "users_reset": 0
        }
        
        # For demo purposes, we can only clear through admin API
        # You would need to add these endpoints to your admin Lambda
        
        return jsonify({
            "status": "info",
            "message": "Please clear data directly in MongoDB",
            "commands": [
                "db.points_ledger.deleteMany({})",
                "db.transactions.deleteMany({})",
                "db.reward_logs.deleteMany({})",
                "db.users.updateMany({}, {$set: {available_points: 0, total_points: 0}})"
            ]
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

        
@app.route('/api/test/health', methods=['GET'])
def health_check():
    """Check if both Lambda services are responding"""
    health = {
        "flask_app": "ok",
        "admin_service": "unknown",
        "loyalty_program": "unknown"
    }
    
    # Test admin service
    try:
        admin_result = call_admin_api("list_rules", {})
        if admin_result.get("status_code") == 200 or "data" in admin_result:
            health["admin_service"] = "ok"
        else:
            health["admin_service"] = "error"
    except:
        health["admin_service"] = "unreachable"
    
    # Test loyalty program with dummy transaction
    try:
        test_txn = {
            "transaction": {
                "_id": "health_check_" + str(uuid.uuid4()),
                "user_id": "health_check_user",
                "amount": 1
            }
        }
        loyalty_result = call_loyalty_program(test_txn)
        if loyalty_result.get("status") == "success" or "rewards_applied" in loyalty_result:
            health["loyalty_program"] = "ok"
        else:
            health["loyalty_program"] = "error"
    except:
        health["loyalty_program"] = "unreachable"
    
    return jsonify(health)

# ==========================================
# Error Handlers
# ==========================================
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({"error": "Internal server error"}), 500

# ==========================================
# Run Flask App
# ==========================================
if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 TPAP Loyalty Program Demo Server")
    print("="*60)
    print(f"📍 Dashboard: http://localhost:5000")
    print(f"📍 Rules: http://localhost:5000/rules")
    print(f"📍 Transactions: http://localhost:5000/transactions")
    print(f"📍 Points: http://localhost:5000/points")
    print(f"📍 Campaigns: http://localhost:5000/campaigns")
    print(f"📍 Analytics: http://localhost:5000/analytics")
    print("\n🧪 Test Endpoints:")
    print(f"   POST /api/test/setup-demo - Setup complete demo")
    print(f"   POST /api/test/dummy-transactions - Run test transactions")
    print(f"   POST /api/test/create-sample-rule - Create sample rule")
    print(f"   GET  /api/test/health - Check service health")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)