# TPAP Loyalty Program Demo

A simple Flask-based demo application to showcase the TPAP Loyalty Program functionality.

## Features

- **Rules Management**: Create, view, toggle, and delete loyalty rules
- **Transaction Processing**: Process customer transactions and apply rewards automatically
- **Points Management**: Add and redeem customer points
- **Campaign Management**: Create voucher campaigns and generate bulk vouchers
- **Analytics Dashboard**: View reward statistics, top users, and user reward history

## Project Structure

```
loyalty-demo/
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── templates/
│   ├── index.html             # Dashboard
│   ├── rules.html             # Rules management
│   ├── transactions.html      # Transaction processing
│   ├── points.html            # Points management
│   ├── campaigns.html         # Campaign management
│   └── analytics.html         # Analytics dashboard
└── static/
    ├── style.css              # Minimal CSS styling
    └── script.js              # Common JavaScript functions
```

## Setup Instructions

### 1. Clone or Create Project Directory

```bash
mkdir loyalty-demo
cd loyalty-demo
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create Directory Structure

```bash
mkdir templates static
```

### 5. Add Encryption Module (Important!)

Create a file called `crypto_utils.py` in the same directory as `app.py`:

```python
# crypto_utils.py
import base64

def get_static_key():
    """Return your encryption key"""
    return "your_encryption_key_here"

def encrypt(key, data):
    """Encrypt data - implement your encryption logic"""
    # For demo purposes, returning base64 encoded data
    # Replace with actual encryption in production
    return base64.b64encode(data.encode()).decode()

def decrypt(key, data):
    """Decrypt data - implement your decryption logic"""
    # For demo purposes, returning base64 decoded data
    # Replace with actual decryption in production
    try:
        return base64.b64decode(data.encode()).decode()
    except:
        return data
```

### 6. Run the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

## Usage Guide

### 1. Create Rules First

1. Navigate to **Rules Management**
2. Create a sample rule:
   - Rule Name: "Transaction Reward"
   - Rule Type: "transaction_reward"
   - Min Amount: 100
   - Points per Rupee: 0.1
   - Click "Create Rule"

### 2. Process Transactions

1. Navigate to **Process Transaction**
2. Enter:
   - User ID: `user_123`
   - Amount: `1000`
3. Click "Process Transaction"
4. View rewards applied based on rules

### 3. Manage Points

1. Navigate to **Points Management**
2. Add points manually to a user
3. Or redeem points from a user

### 4. Create Campaigns

1. Navigate to **Campaigns**
2. Create a campaign:
   - Campaign Name: "New Year Sale"
   - Value: 200
   - Expiry Days: 30
3. Use the Campaign ID to generate vouchers

### 5. View Analytics

1. Navigate to **Analytics**
2. View reward statistics
3. Check top users by points
4. View individual user reward history

## API Endpoints

The Flask app calls these Lambda endpoints:

- **Admin Service**: `https://9b1ckmr1rg.execute-api.ap-south-1.amazonaws.com/production/loyaltyAdminService`
- **Loyalty Program**: `https://9b1ckmr1rg.execute-api.ap-south-1.amazonaws.com/production/loyaltyProgram`

## Example Rule Configuration

```json
{
  "rule_name": "High Value Purchase Bonus",
  "priority": 5,
  "conditions": {
    "min_amount": 5000
  },
  "actions": {
    "type": "high_value_purchase",
    "bonus_points": 500
  },
  "stop_processing": false
}
```

## Example Transaction

```json
{
  "transaction": {
    "_id": "txn_12345",
    "user_id": "user_123",
    "amount": 1500,
    "date": "2026-01-03T10:30:00Z"
  },
  "idempotency_key": "unique_key_12345"
}
```

## Troubleshooting

### Issue: Connection Error to Lambda

- Check if Lambda URLs are correct
- Verify Lambda functions are deployed and accessible
- Check network/firewall settings

### Issue: Encryption Error

- Ensure `crypto_utils.py` is properly implemented
- Verify encryption key matches between Flask app and Lambda functions

### Issue: MongoDB Connection Issues

- This demo calls Lambda functions; MongoDB connection is handled by Lambda
- Check Lambda function logs in AWS CloudWatch

## Notes

- This is a **demo application** for testing and showcasing functionality
- Not intended for production use without proper security enhancements
- Encryption functions are simplified for demo purposes
- No authentication/authorization implemented

## Testing Workflow

1. **Create a rule** → Rules Management
2. **Process a transaction** → Process Transaction
3. **View results** → Analytics
4. **Check user points** → Analytics > User Rewards
5. **Create campaign** → Campaigns
6. **Generate vouchers** → Campaigns

## Production Considerations

For production deployment:

1. Implement proper encryption in `crypto_utils.py`
2. Add authentication and authorization
3. Use environment variables for API URLs
4. Add request rate limiting
5. Implement proper error logging
6. Add input sanitization
7. Use HTTPS only
8. Implement session management
9. Add CSRF protection
10. Deploy behind a reverse proxy (nginx/Apache)

## Support

For issues or questions about the TPAP Loyalty Program, contact your development team.