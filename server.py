cat > server.py << 'EOF'
from flask import Flask, request
import hashlib
import requests
import os

app = Flask(__name__)

# Настройки
TOKEN = "8501563790:AAFVVuSlEb12uTdWsFVpsRJPJUGtRtaBu4E"
SECRET = "ZX5rvyGzZ1S7IHfSJA+bifIH"
BOT_URL = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

# Временная база данных (в реале можно хранить в JSON)
paid_users = set()

@app.route("/", methods=["GET"])
def index():
    return "FollowDay payment server работает!"

@app.route("/notify", methods=["POST"])
def notify():
    data = request.form

    # Извлекаем данные
    notification_type = data.get("notification_type", "")
    operation_id = data.get("operation_id", "")
    amount = data.get("amount", "")
    currency = data.get("currency", "")
    datetime_ = data.get("datetime", "")
    sender = data.get("sender", "")
    codepro = data.get("codepro", "false")
    label = data.get("label", "")
    sha1_hash = data.get("sha1_hash", "")

    # Проверяем SHA1-хэш
    s = f"{notification_type}&{operation_id}&{amount}&{currency}&{datetime_}&{sender}&{codepro}&{SECRET}&{label}"
    hash_check = hashlib.sha1(s.encode("utf-8")).hexdigest()

    if sha1_hash != hash_check:
        return "error: invalid hash", 400

    # Сохраняем оплату
    paid_users.add(label)

    # Сообщаем пользователю
    message = f"✅ Оплата подтверждена! Подписка активирована для кода: {label}"
    requests.post(BOT_URL, json={
        "chat_id": label,
        "text": message
    })

    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
EOF