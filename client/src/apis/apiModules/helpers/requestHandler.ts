import * as apiTypes from "./apiTypes";
import axios, { AxiosError, AxiosRequestConfig, AxiosResponse } from "axios";


export class RequestHandler<I> {
    httpRequestParams: apiTypes.HttpRequestParams<I>;

    constructor(params: {
        httpRequestParams: apiTypes.HttpRequestParams<I>;
    }) {
        this.httpRequestParams = params.httpRequestParams;
    }

    /**
     * Executes an HTTP request using Axios.
     *
     * # Returns 
     * A `Promise<HttpResponse>` that resolves to an object with:
     *   - `status`: The HTTP status code.
     *   - `body`: The response data, which can be:
     *     1. The expected data on success (for status codes 200 or 201).
     *     2. A simple error message string in rare cases.
     * 
     * # Notes
     * Our Nanoservice error in the backend is built like `HttpResponse::build(status_code).json(self.message.clone())`.
     * This means its only the message field of the Nanoservice error which is serialized to JSON returning only a string.
     * This means from Axios's pov response.data is a raw string - not an object with "message" and "status" fields.
     */
    async performHttpRequest(): Promise<apiTypes.HttpResponse> {
        const config: AxiosRequestConfig = {
            url: this.httpRequestParams.url,
            method: this.httpRequestParams.httpMethod,
            headers: {
                "Content-Type": "application/json",
                ...(this.httpRequestParams.jwt ? { token: this.httpRequestParams.jwt } : {}),
                ...(this.httpRequestParams.customHeaders ?? {}),
            },
            ...(this.httpRequestParams.args ? { data: this.httpRequestParams.args } : {}),
        };
    
        try {
            const response: AxiosResponse = await axios(config);
        
            // Check for standard success codes
            if (response.status === 200 || response.status === 201) {
                let parsedBody: unknown = response.data;
        
                if (!parsedBody || (typeof parsedBody === "string" && parsedBody.trim().length === 0)) {
                    parsedBody = {};
                }
        
                return { status: response.status, body: parsedBody };
            }
        
            // Handle unexpected status codes (rare with Axios if it doesn't throw for errors)
            console.error(`Unexpected response code: ${response.status}. Response body - ${response.data}`);
            return {
                status: response.status,
                body: `Unexpected response code: ${response.status}.`,
            };

        } catch (error) {
            if (axios.isAxiosError(error)) {
                const axiosError = error as AxiosError<string>;
        
                if (axiosError.response) {
                    // Error responses from the backend with a status code
                    return {
                        status: axiosError.response.status,
                        body: axiosError.response.data || "Unknown Error",
                    };
                } else if (axiosError.request) {
                    // Network errors or server unreachable
                    return {
                        status: 0,
                        body: "Network error or server unreachable",
                    };
                } else {
                    // JSON parsing errors or unexpected Axios errors
                    return {
                        status: 500,
                        body: "Invalid JSON in response or unexpected error",
                    };
                }
            }
    
            // Handle unexpected non-Axios errors
            console.error("Unexpected error:", error);
            return { status: 500, body: "Unexpected error occurred" };
        }
    }
}

