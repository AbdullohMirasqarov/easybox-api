from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.db import Base, engine
from app.core.seed import seed_if_empty
from app.routers import admin_boxes, admin_products, boxes, cart, orders

app = FastAPI(title="Gift Boxes API", version="0.1.0")

# Frontend alohida origin bo'lsa (localhost) uchun
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # MVP: keyin aniq origin qiling
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)
seed_if_empty()

app.include_router(boxes.router, prefix="/api", tags=["boxes"])
app.include_router(cart.router, prefix="/api", tags=["cart"])
app.include_router(orders.router, prefix="/api", tags=["orders"])


app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(admin_products.router)
app.include_router(admin_boxes.router)


@app.get("/health")
def health():
    return {"ok": True}