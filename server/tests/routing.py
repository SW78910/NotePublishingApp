from enum import Enum
import os

CURRENT_FILE_PATH = os.path.abspath(__file__)
CURRENT_DIR = os.path.dirname(CURRENT_FILE_PATH)
API_PATH = os.path.join(CURRENT_DIR, "api_calls")


class ApiCallsSql(Enum):
    OBSERVATION_READINGS = os.path.join(API_PATH, "observations", "readings", "sql")
    OBSERVATION_RANGES = os.path.join(API_PATH, "observations", "ranges", "sql")
    BLOOD_READINGS = os.path.join(API_PATH, "bloods", "readings", "sql")
    BLOOD_RANGES = os.path.join(API_PATH, "bloods", "ranges", "sql")


if __name__ == "__main__":
    print(API_PATH)