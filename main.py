import os
import asyncio
from fastapi import FastAPI
import httpx
import openai

# ───────────────────────────────
# CONFIGURACIÓN
# ───────────────────────────────
app = FastAPI()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")
openai.api_key = os.getenv("OPENAI_API_KEY")

# URL del bot de ventas
SALES_PUBLIC_URL = os.getenv("SALES_PUBLIC_URL", "https://vendedorbt.onrender.com")

# ───────────────────────────────
# FUNCIÓN PRINCIPAL
# ───────────────────────────────
async def publicar_en_instagram():
    """Toma los productos nuevos del bot de ventas y los publica con caption generado."""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{SALES_PUBLIC_URL}/productos")
            productos = resp.json()

        if not productos:
            print("[MARKETING] No hay productos para publicar aún.")
            return

        for p in productos:
            titulo = p["titulo"]
            categoria = p["categoria"]
            link = p["link_afiliado"]

            # Generar caption con IA si hay API key
            caption = f"🔥 {titulo}\nCategoría: {categoria}\nCompra aquí 👉 {link}"
            if openai.api_key:
                prompt = f"Escribe un texto breve y persuasivo para vender {titulo} en Instagram."
                r = await openai.ChatCompletion.acreate(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                )
                caption = r.choices[0].message.content.strip()

            # Simulación de publicación (más adelante se integrará Meta API)
            print(f"[MARKETING] 📢 Publicado en Instagram:\n{caption}\n")

    except Exception as e:
        print(f"[ERROR MARKETING] {e}")

# ───────────────────────────────
# RUTAS
# ───────────────────────────────
@app.get("/")
def home():
    return {"ok": True, "message": "Bot de Marketing activo 🚀"}

@app.post("/debug/run")
async def debug_run():
    asyncio.create_task(publicar_en_instagram())
    return {"ok": True, "message": "Publicación iniciada (background)"}

# ───────────────────────────────
# MAIN
# ───────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=10000)
