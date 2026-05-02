import os

import dotenv
from sqlmodel import create_engine

dotenv.load_dotenv()
engine = create_engine(
    url="sqlite:///{}".format(
        os.getenv("DB_PATH", "anydive.db"),
    ),
    echo=False,
    future=True,
)
