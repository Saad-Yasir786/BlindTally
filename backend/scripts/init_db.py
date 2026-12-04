from app import models
from app.db import Base, db_alive, engine


def main():
    if not db_alive():
        print("cannot reach the database, check DATABASE_URL and that postgres is running")
        raise SystemExit(1)
    Base.metadata.create_all(engine)
    print("tables:", ", ".join(sorted(Base.metadata.tables)))


if __name__ == "__main__":
    main()
