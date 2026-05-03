import os

import dotenv
from sqlmodel import create_engine

from anydive.user_model_manager import UserModelManager

dotenv.load_dotenv()
engine = create_engine(
    url="sqlite:///{}".format(
        os.getenv("DB_PATH", "anydive.db"),
    ),
    echo=False,
    future=True,
)

user_manager = UserModelManager(os.getenv("USER_KB_PATH", "user.ttl"))
