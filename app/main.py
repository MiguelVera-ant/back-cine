from fastapi import FastAPI
from app.routers import router
import logging
import uvicorn
from fastapi.middleware.cors import CORSMiddleware

if __name__ == "__main__":
    uvicorn.run("main:app", host="localhost", port=8000, reload=True, debug=True)
# Configura logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("CINEMA_BD_MAIN")

app = FastAPI(
    title="API Cine",
    description="Backend para gestión de cine",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Log: inicio de aplicación
logger.info("Inicializando API Cine...")

# Incluye rutas
app.include_router(router)
logger.info("Rutas registradas correctamente")