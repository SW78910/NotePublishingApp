import { z } from "zod";
import { UserEndpointTypes, UserEndpointTypeMap, userEndpointSchemas, UserEndpointInputTypes } from "../apiSchemas/userSchemas";
import { RequestHandler } from "../helpers/requestHandler";
import * as apiTypes from "../helpers/apiTypes";
import { UserResponse } from "../apiSchemas/userResponse";
import { UserUrl } from "../url/userUrl";


type RequestHandlerInit<I> = {
    url: string;
    method: apiTypes.HttpMethod;
    args: I;
    jwt: string | null;
    customHeaders?: Record<string, string>;
};

export class UserApiFactory {
    private static instance: UserApiFactory;

    private constructor() {}

    public static getInstance(): UserApiFactory {
        if (!UserApiFactory.instance) {
            UserApiFactory.instance = new UserApiFactory();
        }
        return UserApiFactory.instance;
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

    private parseHttpResponse<T extends UserEndpointTypes>(
        response: apiTypes.HttpResponse,
        outputSchema: z.ZodType<UserEndpointTypeMap[T][1], z.ZodTypeDef, unknown>,
        responseType: T
    ): UserResponse<T> {
        if (response.status === 200 || response.status === 201) {
            try {
                const parsedResponse: UserEndpointTypeMap[T][1] = outputSchema.parse(response.body);
                return new UserResponse<T>({
                    code: 0,
                    type: responseType,
                    errorMessage: null,
                    response: parsedResponse,
                });

            } catch (error) {
                console.error(`Error parsing the return schema of the request. Error - ${error}. Response Status - ${response.status}. Response Body - ${response.body}`);
                return new UserResponse<T>({
                    code: 1,
                    type: null,
                    errorMessage: "Error parsing the return schema of the request.",
                    response: null,
                });
            }

        } else if (response.status === 0) {
            console.error(`Error status - ${response.status}. Error body - ${response.body}`);
            return new UserResponse<T>({
                code: 1,
                type: null,
                errorMessage:
                "The action failed due to an internet connection issue. Please check your connection and try again.",
                response: null,
            });

        } else {
            console.error(`Error status - ${response.status}. Error body - ${response.body}`);
            return new UserResponse<T>({
                code: 1,
                type: null,
                errorMessage: "The action failed. Please try again.",
                response: null,
            });
        };
    }

    private async executeRequest<I, T extends UserEndpointTypes>(
        requestHandlerInit: RequestHandlerInit<I>,
        endpoint: T
    ): Promise<UserResponse<T>> {
        const outputSchema = userEndpointSchemas[endpoint].output;
        const requestHandler = this.requestHandlerInit<I>(requestHandlerInit);

        try {
            const httpResponse = await requestHandler.performHttpRequest();
            return this.parseHttpResponse(httpResponse, outputSchema, endpoint);

        } catch (error) {
            console.error(`Error - ${error}`);
            return new UserResponse<T>({
                code: 1,
                type: null,
                errorMessage: "An unexpected error occurred. Please try again.",
                response: null,
            });
        }
    }

    public async confirmUser(input: UserEndpointInputTypes<"confirmUser">): Promise<UserResponse<"confirmUser">> {
        const requestHandlerInit: RequestHandlerInit<UserEndpointInputTypes<"confirmUser">> = {
            url: new UserUrl().confirmUser,
            method: "post",
            args: input,
            jwt: null,
        };

        return this.executeRequest<UserEndpointInputTypes<"confirmUser">, "confirmUser">(
            requestHandlerInit,
            "confirmUser"
        );
    }

    public async createUser(input: UserEndpointInputTypes<"createUser">): Promise<UserResponse<"createUser">> {
        const requestHandlerInit: RequestHandlerInit<UserEndpointInputTypes<"createUser">> = {
            url: new UserUrl().createUser,
            method: "post",
            args: input,
            jwt: null,
        };

        return this.executeRequest<UserEndpointInputTypes<"createUser">, "createUser">(
            requestHandlerInit,
            "createUser"
        );
    }
    
    public async getIndividualUser(input: UserEndpointInputTypes<"getIndividualUser">, jwt: string): Promise<UserResponse<"getIndividualUser">> {
        const requestHandlerInit: RequestHandlerInit<UserEndpointInputTypes<"getIndividualUser">> = {
            url: new UserUrl().getIndividualUser,
            method: "get",
            args: input,
            jwt: jwt,
        };

        return this.executeRequest<UserEndpointInputTypes<"getIndividualUser">, "getIndividualUser">(
            requestHandlerInit,
            "getIndividualUser"
        );
    }

    public async loginUser(input: UserEndpointInputTypes<"loginUser">): Promise<UserResponse<"loginUser">> {
        const requestHandlerInit: RequestHandlerInit<UserEndpointInputTypes<"loginUser">> = {
            url: new UserUrl().loginUser,
            method: "post",
            args: input,
            jwt: null,
        };

        return this.executeRequest<UserEndpointInputTypes<"loginUser">, "loginUser">(
            requestHandlerInit,
            "loginUser"
        );
    }

    public async passwordReset(input: UserEndpointInputTypes<"passwordReset">): Promise<UserResponse<"passwordReset">> {
        const requestHandlerInit: RequestHandlerInit<UserEndpointInputTypes<"passwordReset">> = {
            url: new UserUrl().passwordReset,
            method: "post",
            args: input,
            jwt: null,
        };

        return this.executeRequest<UserEndpointInputTypes<"passwordReset">, "passwordReset">(
            requestHandlerInit,
            "passwordReset"
        );
    }

    public async passwordResetRequest(input: UserEndpointInputTypes<"passwordResetRequest">): Promise<UserResponse<"passwordResetRequest">> {
        const requestHandlerInit: RequestHandlerInit<UserEndpointInputTypes<"passwordResetRequest">> = {
            url: new UserUrl().passwordResetRequest,
            method: "post",
            args: input,
            jwt: null,
        };

        return this.executeRequest<UserEndpointInputTypes<"passwordResetRequest">, "passwordResetRequest">(
            requestHandlerInit,
            "passwordResetRequest"
        );
    }

    public async refreshToken(input: UserEndpointInputTypes<"refreshToken">, jwt: string): Promise<UserResponse<"refreshToken">> {
        const requestHandlerInit: RequestHandlerInit<UserEndpointInputTypes<"refreshToken">> = {
            url: new UserUrl().refreshToken,
            method: "post",
            args: input,
            jwt: jwt,
        };

        return this.executeRequest<UserEndpointInputTypes<"refreshToken">, "refreshToken">(
            requestHandlerInit,
            "refreshToken"
        );
    }

    public async softDeleteUser(input: UserEndpointInputTypes<"softDeleteUser">, jwt: string): Promise<UserResponse<"softDeleteUser">> {
        const requestHandlerInit: RequestHandlerInit<UserEndpointInputTypes<"softDeleteUser">> = {
            url: new UserUrl().softDeleteUser,
            method: "post",
            args: input,
            jwt: jwt,
        };

        return this.executeRequest<UserEndpointInputTypes<"softDeleteUser">, "softDeleteUser">(
            requestHandlerInit,
            "softDeleteUser"
        );
    }

    public async hardDeleteUser(input: UserEndpointInputTypes<"hardDeleteUser">, jwt: string): Promise<UserResponse<"hardDeleteUser">> {
        const requestHandlerInit: RequestHandlerInit<UserEndpointInputTypes<"hardDeleteUser">> = {
            url: new UserUrl().hardDeleteUser,
            method: "post",
            args: input,
            jwt: jwt,
        };

        return this.executeRequest<UserEndpointInputTypes<"hardDeleteUser">, "hardDeleteUser">(
            requestHandlerInit,
            "hardDeleteUser"
        );
    }

    public async updateName(input: UserEndpointInputTypes<"updateName">, jwt: string): Promise<UserResponse<"updateName">> {
        const requestHandlerInit: RequestHandlerInit<UserEndpointInputTypes<"updateName">> = {
            url: new UserUrl().updateName,
            method: "post",
            args: input,
            jwt: jwt,
        };

        return this.executeRequest<UserEndpointInputTypes<"updateName">, "updateName">(
            requestHandlerInit,
            "updateName"
        );
    }
}
