# Bot de precios — Final Mundial 2026

Revisa el precio de entradas en varios sitios y te avisa por WhatsApp cuando bajan.
Corre gratis en GitHub Actions (no necesitás dejar tu compu prendida).

## ⚠️ Importante antes de arrancar

1. **Los selectores CSS de `monitor.py` son un punto de partida**, no una garantía.
   Cada sitio (FIFA, StubHub, Viagogo, SeatGeek...) cambia su diseño seguido y
   varios cargan el precio con JavaScript o detectan bots. Puede que tengas que
   ajustar el `price_selector` de cada sitio inspeccionando la página vos mismo
   (click derecho sobre el precio → "Inspeccionar").
2. **No cubre "todos" los sitios de reventa** — armé una base con los 4 más
   grandes. Sumar uno nuevo es copiar un bloque en `SITES` dentro de `monitor.py`.
3. Revisá los **términos de uso** de cada sitio: algunos prohíben el scraping
   automatizado. Esto es para uso personal (avisarte a vos mismo), no para
   revender ni hacer scraping masivo.

## Paso 1 — Activar WhatsApp con CallMeBot (gratis, 2 minutos)

1. Agregá este número a tus contactos de WhatsApp: **+34 644 91 07 79**
   (Este número puede cambiar con el tiempo. Si no te deja agregarlo o no
   te responde, confirmá el número actual en
   https://www.callmebot.com/blog/free-api-whatsapp-messages/, sección "Setup", punto 1.)
2. Enviale por WhatsApp el mensaje: `I allow callmebot to send me messages`
3. Te va a responder con tu **API key** (un número). Guardalo.

## Paso 2 — Subir este proyecto a GitHub

1. Creá un repositorio nuevo en GitHub. **Hacelo público** (no privado):
   así los minutos de GitHub Actions son gratis e ilimitados. Con el cron
   configurado a cada 5 minutos, un repo privado se queda sin minutos
   gratis (2000/mes) en menos de un día. No hay ningún dato sensible en
   el código — tu teléfono y API key van como "Secrets" y nunca se muestran
   en el repo ni en los logs, sea público o privado.
2. Subí esta carpeta completa (`monitor.py`, `requirements.txt`, `.github/`, `README.md`).

## Nota sobre la frecuencia (cada 5 minutos)

Está configurado para correr cada 5 minutos — el mínimo que permite GitHub
Actions. Dos cosas a tener en cuenta:
- GitHub **no garantiza exactitud**: en momentos de mucha demanda en la
  plataforma, puede atrasarse unos minutos.
- Cuando termines de necesitarlo (domingo), **desactivá el workflow**
  yendo a la pestaña Actions → "Chequear precios de entradas" → los tres
  puntos (`...`) → "Disable workflow". Así dejás de gastar minutos y de
  pegarle a los sitios sin necesidad.

## Paso 3 — Configurar los "Secrets" en GitHub

En tu repo: **Settings → Secrets and variables → Actions → New repository secret**

Agregá dos secrets:
- `CALLMEBOT_PHONE` → tu número con código de país, sin espacios ni "+" (ej: `5491122334455`)
- `CALLMEBOT_APIKEY` → el que te dio CallMeBot por WhatsApp

## Paso 4 — Probarlo

Andá a la pestaña **Actions** de tu repo → elegí "Chequear precios de entradas"
→ botón **Run workflow**. Así lo corrés manualmente sin esperar el cron.

Después de eso, va a correr solo **cada 3 horas** (configurable en
`.github/workflows/check-tickets.yml`, línea del `cron`).

## Cómo agregar un sitio nuevo

Abrí `monitor.py`, buscá la lista `SITES` y copiá un bloque:

```python
{
    "name": "Nombre del sitio",
    "url": "https://url-exacta-de-la-busqueda-o-entrada",
    "price_selector": "selector-css-del-precio",
    "wait_selector": "body",
},
```

Para encontrar el `price_selector`: abrí la página en Chrome, clic derecho
sobre el número del precio → Inspeccionar → fijate la clase del elemento.

## Cómo funciona la comparación

Cada corrida guarda el último precio visto por sitio en `prices.json`
(el workflow lo commitea solo). Si el precio nuevo es **menor** al guardado,
te manda el WhatsApp. Si no pudo leer un precio (selector roto, bloqueo del
sitio, etc.), te avisa por log en Actions pero no rompe el resto del chequeo.
