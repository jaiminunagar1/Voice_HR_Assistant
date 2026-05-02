import os
from pathlib import Path


from dotenv import load_dotenv
from pathlib import Path as _Path

# Load .env automatically if it exists (local dev). Safe in production where .env won't be present.
_env_file = _Path(__file__).parent.parent / ".env"
if _env_file.exists():
    load_dotenv(dotenv_path=_env_file)

PROJECT_ROOT = Path(__file__).parent.parent


class Constants:

    DEBUG_MODE = os.environ.get("DEBUG_MODE")
    DEBUG = os.environ.get("DEBUG", "False").lower() == "true"


    class Database:
        DB_SERVER = os.environ.get("DB_SERVER")  
        DB_DATABASE = os.environ.get("DB_DATABASE")  
        DB_USERNAME = os.environ.get("DB_USERNAME")  
        DB_PASSWORD = os.environ.get("DB_PASSWORD")
        SCHEDULE_INTERVIEW = """
                EXEC [dbo].[sp_schedule_interview]
                    @name             = :name,
                    @role             = :role,
                    @experience_years = :experience_years,
                    @preferred_time   = :preferred_time,
                    @source           = :source
            """
        CHECK_AVAILABILITY = """
                EXEC [dbo].[sp_check_availability]
                    @role = :role
            """
        CANCEL_UPDATE_INTERVIEW = """
                EXEC [dbo].[sp_cancel_update_interview]
                    @name     = :name,
                    @action   = :action,
                    @new_time = :new_time
            """

    class Paths:
        LOG_FILE = os.path.join(PROJECT_ROOT, "logs", "app.log")

