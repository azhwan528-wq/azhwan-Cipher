import subprocess
import os
from flask import Flask, request, jsonify

app = Flask(__name__)

# ایجاد یک پوشه موقت برای اجرای دستورات (در RAM مدیریت می‌شود)
TEMP_DIR = "/tmp/azhwan_exec"
os.makedirs(TEMP_DIR, exist_ok=True)

@app.route('/execute', methods=['GET'])
def execute():
    """
    این تابع دستور را می‌گیرد، اجرا می‌کند و نتیجه را برمی‌گرداند.
    هیچ فایلی روی دیسک اصلی سرور ذخیره نمی‌شود.
    """
    lang = request.args.get('lang')
    # تمام آرگومان‌های بعدی را به عنوان دستور در نظر می‌گیریم
    args_str = request.args.get('args', '')

    if not lang or not args_str:
        return "Error: Missing language or command", 400

    # ساخت دستور نهایی (مثلاً: python3 test.py)
    # ما از پایتون استاندارد لینوکس استفاده می‌کنیم
    full_command = f"{lang} {args_str}"

    try:
        # اجرای دستور در محیط ایزوله
        # shell=True اجازه می‌دهد دستورات پیچیده اجرا شوند
        # capture_output خروجی را در RAM نگه می‌دارد
        result = subprocess.run(
            full_command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=15, # جلوگیری از اشغال شدن همیشگی سرور
            cwd=TEMP_DIR # اجرای دستور در پوشه موقت
        )

        if result.returncode == 0:
            # اگر اجرا موفق بود، فقط خروجی را برگردان
            return result.stdout
        else:
            # اگر خطا داد، پیام خطا را برگردان
            return f"Runtime Error:\n{result.stderr}", 400

    except subprocess.TimeoutExpired:
        return "Error: Process timed out (Too heavy for server)", 408
    except Exception as e:
        return f"System Error: {str(e)}", 500

if __name__ == "__main__":
    # سرور روی پورت 8080 اجرا می‌شود که استاندارد Fly.io است
    app.run(host='0.0.0.0', port=8080)
