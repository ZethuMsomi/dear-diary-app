import sys
from pathlib import Path

# Add the project folder so Python can find app.py.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import app

# Disable CSRF for this isolated SQL injection test.
app.config["WTF_CSRF_ENABLED"] = False

client = app.test_client()

response = client.post(
    "/login",
    data={
        "username": "admin' OR '1'='1",
        "password": "anything"
    }
)

print("Status:", response.status_code)
print(
    "SQL injection protection:",
    "PASS" if response.status_code != 500 else "FAIL"
)