

class ObservationURLs:
    def __init__(self) -> None:
        self.base: str = "http://0.0.0.0:5008"
        self.ranges: str = self.base + "/v1/observations/ranges"
        self.readings: str = self.base + "/v1/observations/reading"


class BloodURLs:
    def __init__(self) -> None:
        self.base: str = "http://0.0.0.0:5008"
        self.ranges: str = self.base + "/v1/blood/ranges"
        self.readings: str = self.base + "/v1/bloods/reading"

