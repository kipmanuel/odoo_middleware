from fastapi import FastAPI, Request, HTTPException
import requests

app = FastAPI()

# Your Odoo API credentials
ODOO_URL = "https://yourcompany.odoo.com/jsonrpc"
ODOO_DB = "your_db_name"
ODOO_USER = "your_email"
ODOO_API_KEY = "your_api_key"

SECRET_TOKEN = "supersecret123"

@app.post("/webhook")
async def receive_webhook(request: Request):
    headers = request.headers
    if headers.get("x-secret-token") != SECRET_TOKEN:
        raise HTTPException(status_code=403, detail="Forbidden")

    data = await request.json()
    # Extract relevant fields
    payer_name = data.get("payer_name")
    payer_phone = data.get("payer_phone")
    payer_email = data.get("payer_email")
    amount = data.get("amount")
    reference = data.get("reference")
    note = data.get("note")

    # Prepare Odoo Lead payload
    lead_payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "service": "object",
            "method": "execute_kw",
            "args": [
                ODOO_DB,
                2,  # user_id, usually 2 for admin
                ODOO_API_KEY,
                "crm.lead",
                "create",
                [{
                    "name": f"Payment {reference} - KES {amount}",
                    "contact_name": payer_name,
                    "phone": payer_phone,
                    "email_from": payer_email,
                    "expected_revenue": amount,
                    "description": note
                }]
            ]
        },
        "id": 1
    }

    response = requests.post(ODOO_URL, json=lead_payload)
    return {"status": response.status_code, "response": response.json()}
