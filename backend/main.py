import logging
import logging.config

from fastapi import FastAPI, applications
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from fastapi.staticfiles import StaticFiles
from uvicorn.config import LOGGING_CONFIG

from src.asset.router import router as asset_router
from src.device.router import router as device_router
from src.external.xinan.router import router as xinan_router
from src.ipdb.router import router as ipdb_router
from src.network.router import router as network_router
from src.user.auth import router as auth_router
from src.user.router import router as user_router

LOGGING_CONFIG["formatters"]["default"]["fmt"] = "%(asctime)s - %(levelprefix)s %(message)s"
LOGGING_CONFIG["formatters"]["access"]["fmt"] = "%(asctime)s - %(levelprefix)s %(client_addr)s - \"%(request_line)s\" %(status_code)s"
logging.config.dictConfig(LOGGING_CONFIG)


# 替换本地swagger ui静态资源
def swagger_monkey_patch(*args, **kwargs):
    return get_swagger_ui_html(*args, **kwargs,
                               swagger_js_url="/static/swagger-ui-dist/swagger-ui-bundle.js",
                               swagger_css_url="/static/swagger-ui-dist/swagger-ui.css",
                               swagger_favicon_url="/static/swagger-ui-dist/favicon.png")


applications.get_swagger_ui_html = swagger_monkey_patch


app = FastAPI()

origins = [
    "http://localhost:3000",
    "http://192.168.12.92",
    "https://192.168.12.92",
    "http://192.168.12.92:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app_v1 = FastAPI(title="cmdb")
app_v1.include_router(auth_router)
app_v1.include_router(user_router)
app_v1.include_router(network_router)
app_v1.include_router(ipdb_router)
app_v1.include_router(device_router)
app_v1.include_router(asset_router)
app_v1.include_router(xinan_router)

app.mount("/api/v1", app_v1)
app.mount("/static", StaticFiles(directory="static"), name="static")


# 外部接口文档
def external_openapi():
    openapi_schema = get_openapi(
        title="外部接口文档",
        version="1.0.0",
        description="外部接口文档",
        routes=app_v1.routes,
    )
    # 保留所有包含"external"的路由
    external_paths = ["/external", "/login"]
    full_paths = {}
    for path, path_item in openapi_schema["paths"].items():
        if any(p in path for p in external_paths):
            full_path = f"/api/v1{path}"
            full_paths[full_path] = path_item

    openapi_schema["paths"] = full_paths
    return openapi_schema


@app_v1.get("/external-docs", include_in_schema=False)
async def external_custom_ui():
    return applications.get_swagger_ui_html(
        openapi_url="/api/v1/external-openapi.json",
        title="外部接口文档"
    )


@app_v1.get("/external-openapi.json", include_in_schema=False)
async def get_external_openapi():
    return external_openapi()

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
#     uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
