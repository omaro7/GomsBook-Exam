from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager, suppress
import asyncio, logging
from .extraction_schema import migrate
from .extractions import router
from .admin_auth import router as admin_router, migrate_admin
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from .db import create_db_engine
from .question_package import router as package_router
from .question_bank import router as bank_router, migrate_bank

from .learning_media import router as learning_router

from .knowledge import router as knowledge_router, migrate_knowledge

from .flashcards import admin as flashcard_admin, public as flashcard_public, migrate_flashcards

from .learners import router as learner_router, migrate_learners
from .repetition import migrate_repetition
from .mock_exams import router as exam_router, migrate_exams, expire_due

from .publishing import router as publishing_router, migrate_publishing

engine = create_db_engine()

async def expiry_loop():
    while True:
        try:
            await asyncio.to_thread(expire_due)
            await asyncio.to_thread(expire_practice)
        except Exception: logging.getLogger(__name__).exception("Exam expiry sweep failed")
        await asyncio.sleep(15)

@asynccontextmanager
async def lifespan(app):
    migrate(engine)
    migrate_admin(engine)
    migrate_bank(engine)
    migrate_knowledge(engine)
    migrate_flashcards(engine)
    migrate_learners(engine)
    migrate_repetition(engine)
    migrate_exams(engine)
    migrate_publishing(engine)
    sweep=asyncio.create_task(expiry_loop())
    try: yield
    finally:
        sweep.cancel()
        with suppress(asyncio.CancelledError): await sweep

app = FastAPI(title="GomsBook Exam - Auditor", version="0.10.0", root_path="/auditor/api", lifespan=lifespan)
app.include_router(package_router)
app.include_router(router)
app.include_router(admin_router)
app.include_router(bank_router)
app.include_router(learning_router)
app.include_router(knowledge_router)
app.include_router(flashcard_admin)
app.include_router(flashcard_public)
app.include_router(learner_router)
from .practice import router as practice_router
app.include_router(practice_router)
from .practice_records import router as records_router, expire_practice, subjects, glossary
app.include_router(records_router)
# Keep the short practice URLs under the same learner authentication.
app.add_api_route("/practice/subjects", subjects, methods=["GET"])
app.add_api_route("/practice/glossary", glossary, methods=["GET"])
from .practice_issues import router as issues_router
app.include_router(issues_router)
app.include_router(exam_router)
app.include_router(publishing_router)

@app.middleware("http")
async def no_cache_admin(request, call_next):
    response = await call_next(request)
    if "/v1/extractions" in request.url.path or "/v1/admin/" in request.url.path or "/v1/flashcards" in request.url.path or "/v1/learner/" in request.url.path:
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/v1/health")
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return {"status": "ok", "database": "ok", "version": "0.10.0"}


@app.get("/v1/system/status")
def system_status():
    try:
        with engine.connect() as conn:
            version = conn.execute(text("SELECT version FROM schema_metadata WHERE name='auditor'")).scalar_one_or_none()
            age = conn.execute(text("SELECT TIMESTAMPDIFF(SECOND, last_seen, UTC_TIMESTAMP(6)) FROM worker_heartbeat WHERE worker_id='auditor-worker'")).scalar_one_or_none()
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return {"project": "GomsBook-Exam/Auditor", "stage": "09", "version": "0.10.0", "schema_version": version, "api": "ok", "database": "ok", "worker": "ok" if age is not None and 0 <= age < 45 else "offline", "worker_age_seconds": age}
