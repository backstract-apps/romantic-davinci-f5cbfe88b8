

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-e7fbb3d1927945b3968739f20d73b431-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA4NTQ5MzQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhMzM5LWMyMDEtNzc4MS04OGU3LTRiZTJmNjc1OTYzOSJdfSwicnciOnsibnMiOlsiMDE5ZWEzMzktYzIwMS03NzgxLTg4ZTctNGJlMmY2NzU5NjM5Il19fSwicmlkIjoiZDllYjIzOWEtMGMwYi00MWNiLWJjZmYtOWUwZDk3ZDQ1OTQwIn0.3Rok7qvr4841zXcOycu-1Xi27cExI2g5eQAF0JFWczQkjiNT5c4pLUr2k3D9H4hswSnCnrOqiB_0EYmzpUKFBw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

