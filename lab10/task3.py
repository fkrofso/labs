import requests
import matplotlib.pyplot as plt
from datetime import date, timedelta, datetime

VARIANT = 18
CODE = None

list_url = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?json"
currencies = requests.get(list_url, timeout=15).json()

if CODE is None:
    item = currencies[VARIANT - 1]
    CODE, NAME = item["cc"], item["txt"]
else:
    NAME = next((c["txt"] for c in currencies if c["cc"] == CODE), CODE)

print(f"Валюта №{VARIANT}: {CODE} — {NAME}")

end = date.today()
start = end - timedelta(days=30)

url = (
    "https://bank.gov.ua/NBU_Exchange/exchange_site"
    f"?start={start:%Y%m%d}&end={end:%Y%m%d}"
    f"&valcode={CODE.lower()}&sort=exchangedate&order=asc&json"
)
data = requests.get(url, timeout=15).json()

dates = [datetime.strptime(d["exchangedate"], "%d.%m.%Y") for d in data]
rates = [d["rate"] for d in data]

plt.figure(figsize=(10, 5))
plt.plot(dates, rates, marker="o")
plt.title(f"Курс {CODE} до гривні за останній місяць")
plt.xlabel("Дата")
plt.ylabel("Курс, грн")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.show()
