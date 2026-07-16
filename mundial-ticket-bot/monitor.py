"""
Bot de monitoreo de precios de entradas - Mundial 2026 (Final)
================================================================
Revisa precios en varias páginas y avisa por WhatsApp (via CallMeBot)
cuando el precio baja respecto al último chequeo.

CÓMO AGREGAR UN SITIO NUEVO
---------------------------
Sumá un diccionario a la lista SITES con:
  - name: nombre que va a aparecer en la notificación
  - url: la URL exacta de la búsqueda/entrada que querés vigilar
  - price_selector: selector CSS del elemento que contiene el precio
  - wait_selector (opcional): selector que Playwright espera antes de leer
    la página (útil en sitios que cargan el precio con JavaScript)

Los selectores CSS pueden cambiar cuando el sitio actualiza su diseño.
Si un sitio deja de funcionar, lo más probable es que haya que:
  1. Abrir la página en el navegador
  2. Click derecho sobre el precio -> "Inspeccionar"
  3. Copiar el selector (o una clase representativa) y actualizar acá abajo
"""

import json
import os
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
import requests

STATE_FILE = Path(__file__).parent / "prices.json"

# ------------------------------------------------------------------
# 1) CONFIGURÁ ACÁ LOS SITIOS A VIGILAR
# ------------------------------------------------------------------
SITES = [
    {
        "name": "FIFA Tickets - Final",
        "url": "https://www.fifa.com/en/tickets/mens/worldcup/canadamexicousa2026",
        "price_selector": "[class*='price']",
        "wait_selector": "body",
    },
    {
        "name": "StubHub - Final Mundial 2026",
        "url": "https://www.stubhub.com/fifa-world-cup-2026-final-tickets/performer/12345/",
        "price_selector": "[class*='sc-'] [class*='price'], [data-testid*='price']",
        "wait_selector": "body",
    },
    {
        "name": "Viagogo - Final Mundial 2026",
        "url": "https://www.viagogo.com/",
        "price_selector": "[class*='price']",
        "wait_selector": "body",
    },
    {
        "name": "SeatGeek - Final Mundial 2026",
        "url": "https://seatgeek.com/",
        "price_selector": "[class*='price']",
        "wait_selector": "body",
    },
    # Agregá más sitios acá copiando el formato de arriba.
]

# ------------------------------------------------------------------
# 2) CONFIGURACIÓN DE NOTIFICACIONES (WhatsApp via CallMeBot)
# ------------------------------------------------------------------
CALLMEBOT_PHONE = os.environ.get("CALLMEBOT_PHONE")   # tu número, ej: 5491122334455
CALLMEBOT_APIKEY = os.environ.get("CALLMEBOT_APIKEY")  # el que te da CallMeBot


def send_whatsapp(message: str):
    if not CALLMEBOT_PHONE or not CALLMEBOT_APIKEY:
        print("[WARN] Falta configurar CALLMEBOT_PHONE / CALLMEBOT_APIKEY. No se envía WhatsApp.")
        print("Mensaje que se hubiera enviado:", message)
        return
    url = "https://api.callmebot.com/whatsapp.php"
    params = {"phone": CALLMEBOT_PHONE, "text": message, "apikey": CALLMEBOT_APIKEY}
    try:
        r = requests.get(url, params=params, timeout=20)
        print("CallMeBot response:", r.status_code, r.text[:200])
    except Exception as e:
        print("[ERROR] No se pudo enviar WhatsApp:", e)


def parse_price(text: str):
    """Extrae el primer número de un texto tipo '$1,234.56' o 'USD 250'."""
    if not text:
        return None
    match = re.search(r"[\d.,]+", text.replace("\xa0", " "))
    if not match:
        return None
    raw = match.group(0).replace(",", "")
    try:
        return float(raw)
    except ValueError:
        return None


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {}


def save_state(state: dict):
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False))


def check_site(playwright, site: dict):
    browser = playwright.chromium.launch()
    page = browser.new_page(user_agent=(
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ))
    try:
        page.goto(site["url"], timeout=30000, wait_until="domcontentloaded")
        page.wait_for_selector(site.get("wait_selector", "body"), timeout=15000)
        page.wait_for_timeout(2000)  # deja asentar contenido dinámico
        el = page.query_selector(site["price_selector"])
        text = el.inner_text() if el else None
        return parse_price(text)
    except Exception as e:
        print(f"[ERROR] {site['name']}: {e}")
        return None
    finally:
        browser.close()


def main():
    state = load_state()
    changes = []

    with sync_playwright() as p:
        for site in SITES:
            name = site["name"]
            current_price = check_site(p, site)

            if current_price is None:
                print(f"[INFO] {name}: no se pudo leer el precio (revisar selector).")
                continue

            previous_price = state.get(name, {}).get("price")
            print(f"[INFO] {name}: precio actual = {current_price} | anterior = {previous_price}")

            if previous_price is not None and current_price < previous_price:
                changes.append(
                    f"⬇️ {name}\nBajó de ${previous_price} a ${current_price}\n{site['url']}"
                )

            state[name] = {"price": current_price, "url": site["url"]}

    save_state(state)

    if changes:
        message = "🎟️ ¡Bajaron precios de entradas para la final del Mundial 2026!\n\n"
        message += "\n\n".join(changes)
        send_whatsapp(message)
        print("Notificación enviada.")
    else:
        print("Sin bajas de precio esta vez.")


if __name__ == "__main__":
    sys.exit(main())
