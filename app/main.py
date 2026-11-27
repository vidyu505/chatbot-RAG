from fastapi import FastAPI, Depends
from sqlalchemy import text, inspect
from sqlalchemy.orm import Session
from app.routers import auth
from app.routers import admin_files
from app.routers import student
from app.models.user import User
from app.db.database import get_db, engine
from app.db.base import Base
import app.models
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path


app = FastAPI()
app.include_router(auth.router)
app.include_router(admin_files.admin_files_router)
app.include_router(student.student_router)


BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)

@app.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html")


# @app.get("/")
# def home(db: Session = Depends(get_db)):
#     result = db.execute(text("select version()"))

#     return { "database": result.scalar() }


# @app.get("/test-vector")
# def test_vector(db: Session = Depends(get_db)):
#     result = db.execute(
#         text("SELECT extname FROM pg_extension WHERE extname = 'vector'")
#     )
#     return {"pgvector_enabled": result.scalar() is not None}    



# @app.get("/test-tables")
# def test_tables(db: Session = Depends(get_db)):
#     result = db.execute(text("""
#         SELECT tablename
#         FROM pg_tables
#         WHERE schemaname = 'public'
#         ORDER BY tablename
#     """))
#     return {"tables": result.scalars().all()}    



# @app.get("/test-models")
# def test_models():
#     db_inspector = inspect(engine)

#     database_tables = sorted(db_inspector.get_table_names())
#     sqlalchemy_tables = sorted(Base.metadata.tables.keys())

#     return {
#         "database_tables": database_tables,
#         "sqlalchemy_tables": sqlalchemy_tables,
#         "tables_match": database_tables == sqlalchemy_tables
#     }


# @app.get("/me")
# def get_me(current_user: User = Depends(get_current_user)) :
#     return {
#         "id": current_user.id,
#         "email": current_user.email,
#         "type": current_user.type        
#     }






















