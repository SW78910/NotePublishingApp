// RequestHandler.test.ts
import axios, { AxiosResponse, AxiosError } from "axios";
import { RequestHandler } from "./requestHandler";
import * as apiTypes from "./apiTypes";

jest.mock("axios");
const mockedAxios = axios as jest.MockedFunction<typeof axios>;

describe("RequestHandler", () => {
    const dummyParams: apiTypes.HttpRequestParams<any> = {
        url: "http://dummy.url",
        httpMethod: "post",
        jwt: "dummyToken",
        args: { key: "value" },
        customHeaders: { "X-Custom": "header" },
    };

    const createHandler = (params = dummyParams): RequestHandler<any> => {
        return new RequestHandler({ httpRequestParams: params });
    }

    afterEach(() => {
        jest.clearAllMocks();
        // Reset axios.isAxiosError to its default behavior after each test.
        if ((axios.isAxiosError as any).mockRestore) {
            (axios.isAxiosError as any).mockRestore();
        }
    });

    describe("Successful RequestHandler instantiation", () => {
        it("should create a RequestHandler instance with the provided parameters", () => {
            const handler = createHandler();
            expect(handler.httpRequestParams).toEqual(dummyParams);
        });
    });

    describe("Successful HTTP responses", () => {
        it("should return the parsed response for status 200", async () => {
            const axiosResponse = {
                data: { success: true },
                status: 200,
            };
            mockedAxios.mockResolvedValue(axiosResponse);

            const handler = createHandler();
            const result = await handler.performHttpRequest();
            expect(result).toEqual({ status: 200, body: { success: true } });
        });

        it("should return the parsed response for status 201", async () => {
            const axiosResponse = {
                data: { created: true },
                status: 201,
            };
            mockedAxios.mockResolvedValue(axiosResponse);

            const handler = createHandler();
            const result = await handler.performHttpRequest();
            expect(result).toEqual({ status: 201, body: { created: true } });
        });

        it("should return an empty object when response data is empty or whitespace", async () => {
            const axiosResponse = {
                data: "   ",
                status: 200,
            };
            mockedAxios.mockResolvedValue(axiosResponse);

            const handler = createHandler();
            const result = await handler.performHttpRequest();
            expect(result).toEqual({ status: 200, body: {} });
        });

        it("should handle unexpected status codes (non-200/201) by returning an error message", async () => {
            const axiosResponse = {
                data: "Not Found",
                status: 404,
            };
            mockedAxios.mockResolvedValue(axiosResponse);

            const handler = createHandler();
            const result = await handler.performHttpRequest();
            expect(result).toEqual({
                status: 404,
                body: "Unexpected response code: 404.",
            });
        });
    });

    describe("Error handling (Axios errors)", () => {
        it("should return the error response when axios error has a response", async () => {
            // Create a simulated Axios error with a response field.
            const axiosError = {
                name: "AxiosError",
                message: "Bad Request",
                isAxiosError: true,
                response: {
                    data: "Bad Request",
                    status: 400,
                },
            };
            mockedAxios.mockRejectedValue(axiosError);
            // Ensure axios.isAxiosError returns true. 
            // It's not just about the isAxiosError field, but also internal checks which Axios does.
            jest.spyOn(axios, "isAxiosError").mockReturnValue(true);

            const handler = createHandler();
            const result = await handler.performHttpRequest();
            expect(result).toEqual({ status: 400, body: "Bad Request" });
        });

        it("should return a network error message when axios error has a request but no response", async () => {
            const axiosError = {
                name: "AxiosError",
                message: "Network Error",
                isAxiosError: true,
                request: {}, 
            };
            mockedAxios.mockRejectedValue(axiosError);
            jest.spyOn(axios, "isAxiosError").mockReturnValue(true);

            const handler = createHandler();
            const result = await handler.performHttpRequest();
            expect(result).toEqual({
                status: 0,
                body: "Network error or server unreachable",
            });
        });

        it("should return a JSON parsing/unexpected error message when axios error has neither response nor request", async () => {
            const axiosError = {
                name: "AxiosError",
                message: "Some Axios error",
                isAxiosError: true,
            };
            mockedAxios.mockRejectedValue(axiosError);
            jest.spyOn(axios, "isAxiosError").mockReturnValue(true);

            const handler = createHandler();
            const result = await handler.performHttpRequest();
            expect(result).toEqual({
                status: 500,
                body: "Invalid JSON in response or unexpected error",
            });
        });
    });

    describe("Error handling (Non-Axios errors)", () => {
        it("should return an unexpected error message for non-Axios errors", async () => {
            const nonAxiosError = new Error("Non-Axios error");
            mockedAxios.mockRejectedValue(nonAxiosError);
            jest.spyOn(axios, "isAxiosError").mockReturnValue(false);

            const handler = createHandler();
            const result = await handler.performHttpRequest();
            expect(result).toEqual({
                status: 500,
                body: "Unexpected error occurred",
            });
        });
    });
    });
