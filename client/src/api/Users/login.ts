import { UserUrl } from "./url";
import { sleep } from "../../helpers/logicHelpers/sleep"
import { ApiResponse, httpRequest, validateResponse, HttpRequestParams, ApiFunction } from "../helpers"
import * as t from "../../helpers/dataHelpers/dataTypes"


// Define endpoint input schema
const inputSchema = t.object({
    email: t.string,
    password: t.string
})
type InputSchema = t.Infer<typeof inputSchema>


// Define endpoint output schema
const outputSchema = t.object({
    jwt: t.string,
    siteUuid: t.uuid
});
type OutputSchema = t.Infer<typeof outputSchema>


// Type for the login function
export type LoginFunction = ApiFunction<InputSchema, OutputSchema>


// Confirms a user
export async function login(args: InputSchema): Promise<ApiResponse<OutputSchema>> {
    const url = new UserUrl().login;
    const params: HttpRequestParams = {
        url: url,
        httpMethod: "get",
        args: args
    }
    const result = await httpRequest(params)
    // await sleep(400)

    if (result.status === 200) {
        const { valid, error } = validateResponse(outputSchema, result.body)
        if (!valid) {
            return { status: 500, body: { Error: error } } // Return validation error
        }
    }

    return result as ApiResponse<OutputSchema>
}
