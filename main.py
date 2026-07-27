import os
import platform
import requests
from datetime import datetime, timezone

# 🔗 رابط الـ Webhook الخاص بك
WEBHOOK_URL = "https://discord.com/api/webhooks/1531411289522438194/oA-7H0BS21nUakSnZLyHk29IZd72MVzHAH6s349XcNzYDiD2oAYfJlwmc1i6UJpPjVpi"

def get_network_info():
    """جلب معلومات IP والشبكة باستخدام سيرفرات أكثر استقراراً"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    try:
        # المحاولة الأولى عبر ip-api.com (سريع وموثوق)
        response = requests.get("http://ip-api.com/json/", headers=headers, timeout=8)
        if response.status_code == 200:
            data = response.json()
            return {
                "ip": data.get("query", "غير معروف"),
                "country_name": data.get("country", "N/A"),
                "country_code": data.get("countryCode", "N/A"),
                "city": data.get("city", "N/A"),
                "org": data.get("isp", "N/A")
            }
    except Exception:
        pass

    try:
        # محاولة احتياطية فقط لجلب الـ IP في حال فشل السيرفر الأول
        ip_res = requests.get("https://api.ipify.org?format=json", headers=headers, timeout=5)
        if ip_res.status_code == 200:
            return {"ip": ip_res.json().get("ip", "غير معروف")}
    except Exception:
        pass

    return {}

def get_system_info():
    """جلب تفاصيل النظام والجهاز المتاحة في Termux"""
    brand = os.popen("getprop ro.product.brand").read().strip().capitalize()
    model = os.popen("getprop ro.product.model").read().strip()
    android_ver = os.popen("getprop ro.build.version.release").read().strip()
    
    device_name = f"{brand} {model}".strip() if (brand or model) else "غير معروف"

    return {
        "device_name": device_name,
        "android_version": android_ver if android_ver else "N/A",
        "os_system": platform.system(),
        "architecture": platform.machine(),
        "python_version": platform.python_version()
    }

def send_embed_to_discord():
    net_info = get_network_info()
    sys_info = get_system_info()

    embed = {
        "title": "📲 تقرير معلومات الجهاز والشبكة",
        "color": 3447003,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "fields": [
            {
                "name": "📱 معلومات الجهاز والنظام",
                "value": (
                    f"• **اسم الجهاز:** `{sys_info['device_name']}`\n"
                    f"• **نظام أندرويد:** `{sys_info['android_version']}`\n"
                    f"• **المعمارية:** `{sys_info['architecture']}`\n"
                    f"• **إصدار بايثون:** `{sys_info['python_version']}`"
                ),
                "inline": False
            },
            {
                "name": "🌐 معلومات الاتصال والـ IP",
                "value": (
                    f"• **عنوان IP:** `{net_info.get('ip', 'غير معروف')}`\n"
                    f"• **الدولة:** `{net_info.get('country_name', 'N/A')} ({net_info.get('country_code', 'N/A')})`\n"
                    f"• **المدينة:** `{net_info.get('city', 'N/A')}`\n"
                    f"• **مزود الخدمة:** `{net_info.get('org', 'N/A')}`"
                ),
                "inline": False
            }
        ],
        "footer": {
            "text": "Termux Telemetry Log",
            "icon_url": "https://i.imgur.com/afT3fhD.png"
        }
    }

    payload = {
        "username": "Device Info Reporter",
        "avatar_url": "https://i.imgur.com/4M34hi2.png",
        "embeds": [embed]
    }

    try:
        response = requests.post(WEBHOOK_URL, json=payload, timeout=10)
        if response.status_code in [200, 204]:
            print("✅ تم إرسال المعلومات بنجاح إلى ديسكورد!")
        else:
            print(f"❌ فشل الإرسال. كود الاستجابة: {response.status_code}")
    except Exception as e:
        print(f"❌ حدث خطأ أثناء الاتصال: {e}")

if __name__ == "__main__":
    send_embed_to_discord()
