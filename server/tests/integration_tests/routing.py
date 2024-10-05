from enum import Enum
import os

CURRENT_FILE_PATH = os.path.abspath(__file__)
CURRENT_DIR = os.path.dirname(CURRENT_FILE_PATH)
API_PATH = os.path.join(CURRENT_DIR, "api_calls")


class ApiCallsSql(Enum):
    AUTH = os.path.join(API_PATH, "auth", "sql")
    OBSERVATION_RANGES = os.path.join(API_PATH, "components", "sql")


if __name__ == "__main__":
    print(API_PATH)
