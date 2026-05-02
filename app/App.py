from ref.logger import Logger
from config.constants import Constants
import time as time_module
import datetime as dt
from sqlalchemy import Boolean, Column, DateTime, Integer, String, create_engine, text
import os
import sys
from sqlalchemy.orm import Session, sessionmaker, declarative_base
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

Base = declarative_base()

class App:

    logger = Logger.create_logger(log_file=Constants.Paths.LOG_FILE,
                                  file_log=True,
                                  stream_log=True,
                                  build_type=Constants.DEBUG_MODE)

    # Define engine before SessionLocal
    try:
        # Prod connection (for query execution)
        connection_string = (
            "mssql+pyodbc:///?odbc_connect=" + ";".join([
                "DRIVER={ODBC Driver 17 for SQL Server}",
                f"SERVER={Constants.Database.DB_SERVER}",
                f"DATABASE={Constants.Database.DB_DATABASE}",
                f"UID={Constants.Database.DB_USERNAME}",
                f"PWD={Constants.Database.DB_PASSWORD}",
                "Encrypt=yes",
                "TrustServerCertificate=yes",
                "Timeout=10",
                "Connection Timeout=10"
            ])
        )
        elapsed = time_module.time()
        engine = create_engine(
            connection_string,
            pool_pre_ping=True,
            pool_recycle=1800,
            pool_size=3,
            max_overflow=5,
            pool_timeout=5,
            echo=Constants.DEBUG
        )
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info(__name__, f"⏱️ engine initialized in {time_module.time() - elapsed:.2f} seconds")
        logger.info(__name__, "database connection established successfully")
    except Exception as e:
        logger.error(__name__, f"❌ Failed to initialize database connections: {str(e)}")
        raise

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # class Appointment(Base):
    #     __tablename__ = "appointments"
    #     id = Column(Integer, primary_key=True, index=True)
    #     patient_name = Column(String(255), index=True)
    #     reason = Column(String(255), nullable=True)
    #     start_time = Column(DateTime, index=True)
    #     canceled = Column(Boolean, default=False)
    #     created_at = Column(DateTime, default=dt.datetime.utcnow)

    # @staticmethod
    # def init_db(engine) -> None:
    #     Base.metadata.create_all(bind=engine)
        # App.logger.info(__name__, "database tables created successfully")

    def get_db():
        db: Session = App.SessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    # init_db(engine)
