import { UserUrl } from "./url";
import { sleep } from "../../helpers/logicHelpers/sleep"
import { ApiResponse, httpRequest, validateResponse, HttpRequestParams, ApiFunction } from "../helpers"
import * as t from "../../helpers/dataHelpers/dataTypes"


// Define endpoint input schema
const inputSchema = t.object({
    name: t.string,
    email: t.email,
    password: t.string
})
type InputSchema = t.Infer<typeof inputSchema>


// Define endpoint output schema
const outputSchema = t.object({
    name: t.string,
    email: t.email
});
type OutputSchema = t.Infer<typeof outputSchema>


// Type for the createUser function
export type CreateUserFunction = ApiFunction<InputSchema, OutputSchema>


// Confirms a user
export async function createUser(args: InputSchema): Promise<ApiResponse<OutputSchema>> {
    const url = new UserUrl().create
    const params: HttpRequestParams = {
        url: url,
        httpMethod: "post",
        args: args
    }
    const result = await httpRequest(params)
    // await sleep(400)

    if (result.status === 201) {
        const { valid, error } = validateResponse(outputSchema, result.body)
        if (!valid) {
            return { status: 500, body: { Error: error } } // Return validation error
        }
    }

    return result as ApiResponse<OutputSchema>
}
