import axios, { AxiosRequestConfig, AxiosResponse } from "axios"
import * as t from "../helpers/dataHelpers/dataTypes"


// Status code definitions
type StatusCode = 0 | 200 | 201 | 401 | 404 | 409 | 500
type SuccessStatusCode = 200 | 201
type ErrorStatusCode = Exclude<StatusCode, SuccessStatusCode>

// Http method union
type HttpMethod = "get" | "post"

// Error response
type ErrorResponse = { status: ErrorStatusCode; body?: unknown }

// Http response - in the case of an error body will either be -
// 1. Empty JSON if there's an issue with JSON parsing
// 2. Error JSON message
// 3. Not present if offline
export type HttpResponse<Body = any> = { status: SuccessStatusCode; body: Body } | { status: number; body?: any }

// Api method response
export type ApiResponse<Body> = { status: SuccessStatusCode; body: Body } | ErrorResponse

// httpRequest() params
export type HttpRequestParams = {
    url: string
    httpMethod: HttpMethod
    args?: any
    jwt?: string
};

// Define Httprequest function
export async function httpRequest({ url, httpMethod, args, jwt }: HttpRequestParams): Promise<HttpResponse> {
    const config: AxiosRequestConfig = {
        url,
        method: httpMethod,
        headers: {
            "Content-Type": "application/json",
            ...(jwt ? { Authorization: `Bearer ${jwt}` } : {}),
        },
        ...(args ? { data: args } : {}),
    };

    try {
        const response: AxiosResponse = await axios(config);

        if (response.status === 200 || response.status === 201) {
            return { status: response.status, body: response.data }
        }

        // Handle unexpected status codes (rare with Axios if it doesn't throw for errors)
        return { status: response.status, body: response.data || `Unexpected response code: ${response.status}` };
    } catch (error) {
        if (axios.isAxiosError(error)) {
            if (error.response) {
                // Handle error responses from the backend with a status code
                const data = error.response.data || {};
                const errorDetails = {
                    Error: data.Error || "Unknown Error",
                    Message: data.Message || "No additional message provided",
                }
                return { status: error.response.status, body: errorDetails }
            } else if (error.request) {
                // Handle network or server unreachable
                return { status: 0, body: { Error: "Network Error or server unreachable" } }
            } else {
                // Handle JSON parsing errors or unexpected Axios errors
                console.warn("Axios error during JSON parsing or other unexpected issue:", error.message)
                return { status: 500, body: { Error: "Invalid JSON in response or unexpected error" } }
            }
        }
        // Handle unexpected non-Axios errors
        console.warn("Unexpected error:", error);
        return { status: 500, body: { Error: "Unexpected error occurred" } }
    }
}

// Utility function to help validate endpoint results against the given OutputSchema
export function validateResponse<Schema>(schema: t.Validator<Schema>, body: unknown): { valid: boolean; error?: string } {
    const error = schema.validate(body)
    if (error) {
        return { valid: false, error: t.formatError(error) }
    }
    return { valid: true }
}

// This method is used in other modules such as the TransactionQueue - it formats the 
// return error from an endpoint
export function formatResponseError(response: ErrorResponse) {
	const { status, body } = response
	if (body === null) return `${status}: Unkown error.`
	if (body === undefined) return `${status}: Unkown error.`
	if (typeof body === "string") return body
	if (typeof body === "object") {
		if ("Error" in body) {
			if (typeof body.Error === "string") {
				return body.Error
			}
		}
	}
	return `${status}: ${JSON.stringify(body)}`
}

// This is a generic type that can encapsulates the types for the endpoints
export type ApiFunction<Input, Output> = (args: Input) => Promise<ApiResponse<Output>>

export type ApiFunctionNoInput<Output> = () => Promise<ApiResponse<Output>>

