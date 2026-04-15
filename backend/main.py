from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import APP_NAME, APP_VERSION
from db.duckdb_conn import init_database
from routers import health, datasets, import_router, dashboard, charts, meta, ai

# 初始化数据库（建表）
init_database()

app = FastAPI(title=APP_NAME, version=APP_VERSION)

# 允许 CORS，方便后续前端联调
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(health.router)
app.include_router(datasets.router)
app.include_router(import_router.router)
app.include_router(dashboard.router)
app.include_router(charts.router)
app.include_router(meta.router)
app.include_router(ai.router)


@app.get("/")
def root():
    return {"message": f"{APP_NAME} is running", "version": APP_VERSION}
