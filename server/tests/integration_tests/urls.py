

class URLs:
    def __init__(self) -> None:
        self.base: str = "http://0.0.0.0:5004"
        self.auth: str = self.base + "/v1/auth"
        self.components: str = self.base + "/v1/components"

