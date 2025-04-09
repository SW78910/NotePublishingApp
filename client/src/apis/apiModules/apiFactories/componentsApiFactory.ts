import { z } from "zod";
import { RequestHandler } from "../helpers/requestHandler";
import * as apiTypes from "../helpers/apiTypes";
import { ComponentUrl } from "src/apis/apiModules/url/componentUrl";
import { ComponentTypeMap, ComponentEndpointTypes, ComponentEndpointInputTypes, ComponentEndpointOutputTypes } from "src/apis/apiModules/apiSchemas/componentSchemas";
import { ComponentResponse } from "src/apis/apiModules/apiSchemas/componentResponse";


type RequestHandlerInit<I> = {
    url: string;
    method: apiTypes.HttpMethod;
    args: I;
    jwt: string | null;
    customHeaders?: Record<string, string>;
};

export class ComponentsApiFactory {
    private static instance: ComponentsApiFactory;

    private constructor() {}

    public static getInstance(): ComponentsApiFactory {
        if (!ComponentsApiFactory.instance) {
            ComponentsApiFactory.instance = new ComponentsApiFactory();
        }
        return ComponentsApiFactory.instance;
    }

    private requestHandlerInit<I>({
        url,
        method,
        args,
        jwt,
        customHeaders,
    }: RequestHandlerInit<I>): RequestHandler<I> {
        return new RequestHandler<I>({
            httpRequestParams: {
                url,
                httpMethod: method,
                jwt,
                customHeaders,
                args,
            },
        });
    }

    private parseHttpResponse<T extends ComponentEndpointTypes>(
        response: apiTypes.HttpResponse,
        responseType: T
    ): ComponentResponse<T> {
        if (response.status === 200 || response.status === 201) {
            try {
                return new ComponentResponse<T>({
                    code: 0,
                    type: responseType,
                    errorMessage: null,
                    response: response.body,
                });

            } catch (error) {
                console.error(`Error parsing the return schema of the request. Error - ${error}. Response Status - ${response.status}. Response Body - ${response.body}`);
                return new ComponentResponse<T>({
                    code: 1,
                    type: null,
                    errorMessage: "Error parsing the return schema of the request.",
                    response: null,
                });
            }

        } else if (response.status === 0) {
            console.error(`Error status - ${response.status}. Error body - ${response.body}`);
            return new ComponentResponse<T>({
                code: 1,
                type: null,
                errorMessage:
                "The action failed due to an internet connection issue. Please check your connection and try again.",
                response: null,
            });

        } else {
            console.error(`Error status - ${response.status}. Error body - ${response.body}`);
            return new ComponentResponse<T>({
                code: 1,
                type: null,
                errorMessage: "The action failed. Please try again.",
                response: null,
            });
        };
    }

    private async executeRequest<I, T extends ComponentEndpointTypes>(
        requestHandlerInit: RequestHandlerInit<I>,
        endpoint: T
    ): Promise<ComponentResponse<T>> {
        const requestHandler = this.requestHandlerInit<I>(requestHandlerInit);

        try {
            const httpResponse = await requestHandler.performHttpRequest();
            return this.parseHttpResponse(httpResponse, endpoint);

        } catch (error) {
            console.error(`Error - ${error}`);
            return new ComponentResponse<T>({
                code: 1,
                type: null,
                errorMessage: "An unexpected error occurred. Please try again.",
                response: null,
            });
        }
    }

    public async getAllConditions(input: ComponentEndpointInputTypes<"getAllConditions">, jwt: string): Promise<ComponentResponse<"getAllConditions">> {
        const requestHandlerInit: RequestHandlerInit<ComponentEndpointInputTypes<"getAllConditions">> = {
            url: new ComponentUrl().getAllConditions,
            method: "get",
            args: input,
            jwt: jwt,
        };

        return this.executeRequest<ComponentEndpointInputTypes<"getAllConditions">, "getAllConditions">(
            requestHandlerInit,
            "getAllConditions"
        );
    }

    public async getIndividual(input: ComponentEndpointInputTypes<"getIndividual">, jwt: string): Promise<ComponentResponse<"getIndividual">> {
        const requestHandlerInit: RequestHandlerInit<ComponentEndpointInputTypes<"getIndividual">> = {
            url: new ComponentUrl().getIndividual,
            method: "get",
            args: input,
            jwt: jwt,
        };

        return this.executeRequest<ComponentEndpointInputTypes<"getIndividual">, "getIndividual">(
            requestHandlerInit,
            "getIndividual"
        );
    }

    public async getRecursive(input: ComponentEndpointInputTypes<"getRecursive">, jwt: string): Promise<ComponentResponse<"getRecursive">> {
        const requestHandlerInit: RequestHandlerInit<ComponentEndpointInputTypes<"getRecursive">> = {
            url: new ComponentUrl().getRecursive,
            method: "get",
            args: input,
            jwt: jwt,
        };

        return this.executeRequest<ComponentEndpointInputTypes<"getRecursive">, "getRecursive">(
            requestHandlerInit,
            "getRecursive"
        );
    }
    
    public async transactionPost(input: ComponentEndpointInputTypes<"transactionPost">, jwt: string): Promise<ComponentResponse<"transactionPost">> {
        const requestHandlerInit: RequestHandlerInit<ComponentEndpointInputTypes<"transactionPost">> = {
            url: new ComponentUrl().transactionPost,
            method: "post",
            args: input,
            jwt: jwt,
        };

        return this.executeRequest<ComponentEndpointInputTypes<"transactionPost">, "transactionPost">(
            requestHandlerInit,
            "transactionPost"
        );
    }

    public async getDeletedInSpace(input: ComponentEndpointInputTypes<"getDeletedInSpace">, jwt: string): Promise<ComponentResponse<"getDeletedInSpace">> {
        const requestHandlerInit: RequestHandlerInit<ComponentEndpointInputTypes<"getDeletedInSpace">> = {
            url: new ComponentUrl().getDeletedInSpace,
            method: "post",
            args: input,
            jwt: jwt,
        };

        return this.executeRequest<ComponentEndpointInputTypes<"getDeletedInSpace">, "getDeletedInSpace">(
            requestHandlerInit,
            "getDeletedInSpace"
        );
    }
}