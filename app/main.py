from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import ingest, graph, recommend, analyze, metrics, feedback, train, tasks, config


app = FastAPI(title="CAIDR Prototype", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5773",
        "http://127.0.0.1:5773",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



routers = [
    (ingest.router, "ingest"),
    (graph.router, "graph"),
    (recommend.router, "recommend"),
    (analyze.router, "analyze"),
    (metrics.router, "metrics"),
    (feedback.router, "feedback"),
    (train.router, "train"),
    (tasks.router, "tasks"),
    (config.router, "config"),
]

for router, tag in routers:
    app.include_router(router, prefix=f"/api/{tag}", tags=[tag])
    app.include_router(router, prefix=f"/api/v1/{tag}", tags=[tag])



@app.get("/health")
def health_check():
    return {"status": "ok"}

