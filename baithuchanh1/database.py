from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


DATABASE_URL = "mysql+pymysql://root:12345678@localhost:3306/Catering_Menu_Management"

engine= create_engine(DATABASE_URL)

Sessionlocal = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)

def get_db():
    db =Sessionlocal()
    try: 
        yield db
    finally:
        db.close()


Base = declarative_base()

