"""
This file defines the HttpClient class for sending http http_client to services.
"""
import json

import http_client

from http_client.request_method import RequestMethod
from http_client.url_path.endpoints import ServiceEndPoint
from http_client.url_path.protocol import Protocol
from http_client.url_path.service_path import ServicePath
from http_client.url_path import UrlPath


class HttpClient:
    """
    This class is used to send http http_client to the services.

    Attributes:
        url: the url of the http request
        method: the method of the http request
        body: the body of the http request
        response_body: the body of the http response
        response_status_code: the status code of the http response
    """
    def __init__(self, service: ServicePath, end_point: ServiceEndPoint,
                 method: RequestMethod, body: dict = {}, url_params: dict = {}) -> None:
        """
        Constructor for the HttpClient class.

        Args:
            service: the IP address of the service of the http request (derived from the config)
            end_point: the endpoint of the http request
            method: the method of the http request
            body: the body of the http request
            url_params: the parameters to be inserted into the url
        """
        self.url: str = str(UrlPath(protocol=Protocol.HTTP, endpoint=end_point, service=service, params=url_params))
        self.method: RequestMethod = method
        self.body: dict = body
        self.response_body: dict = {}
        self.response_status_code: int = 0

    def send(self) -> None:
        """
        Sends the http request populating the self.response_body and self.response_status_code attributes from the
        response of the http request that was sent.

        Returns: None
        """
        headers = {
            'Content-Type': 'application/json'
        }
        response = http_client.request(
            self.method.value,
            self.url,
            headers=headers,
            data=json.dumps(self.body)
        )

        try:
            self.response_body = response.json()
        except json.JSONDecodeError:
            self.response_body = {}
        self.response_status_code = response.status_code
