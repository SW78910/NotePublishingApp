"""
This file defines the UrlPath class for defining entire url paths.
"""
from http_client.url_path.endpoints import ServiceEndPoint
from http_client.url_path.protocol import Protocol
from http_client.url_path.service_path import ServicePath


class UrlPath:

    def __init__(self, protocol: Protocol, endpoint: ServiceEndPoint, service: ServicePath, params={}) -> None:
        """
        Constructor for the UrlPath class.

        Args:
            protocol: the protocol of the http request
            endpoint: the endpoint of the http request
            service: the IP address of the service of the http request
            params: the parameters to be inserted into the url
        """
        self.protocol: Protocol = protocol
        self.endpoint: ServiceEndPoint = endpoint
        self.service: ServicePath = service
        self.params: dict = params

    def _compile_string(self) -> str:
        """
        Inserts the parameters into the url.

        Returns:
            The url with the parameters inserted.
        """
        url: str = f"{self.protocol}{self.service}/{self.endpoint}"
        for key, value in self.params.items():
            url = url.replace(f"<{key}>", str(value))
        return url

    def __str__(self) -> str:
        return self._compile_string()

    def __repr__(self) -> str:
        return self.__str__()
