from backend.app.db.database import Base, engine
import backend.app.models  # noqa: F401  (registers the tables)

Base.metadata.create_all(bind=engine)
print("Tables created successfully.")
