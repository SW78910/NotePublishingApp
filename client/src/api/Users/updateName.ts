import { UserUrl } from "./url";
import { sleep } from "../../helpers/logicHelpers/sleep"
import { ApiResponse, httpRequest, validateResponse, HttpRequestParams, ApiFunction} from "../helpers"
import * as t from "../../helpers/dataHelpers/dataTypes"
import { getJwt } from "../localStorage/localStorage"


// Define endpoint input schema
const inputSchema = t.object({
    new_name: t.string,
})
type InputSchema = t.Infer<typeof inputSchema>


// Define endpoint output schema
const outputSchema = t.object({
    email: t.string,
    name: t.string
});
type OutputSchema = t.Infer<typeof outputSchema>


// Type for the updateNameUser function
export type UpdateNameUserFunction = ApiFunction<InputSchema, OutputSchema>


// Confirms a user
export async function updateNameUser(args: InputSchema): Promise<ApiResponse<OutputSchema>> {
    const jwt = getJwt()
    if (!jwt) return { status: 500, body: { Error: "Endpoint not hit - no JWT found in localStorage to call endpoint with." }}

    const url = new UserUrl().confirm
    const params: HttpRequestParams = {
        url: url,
        httpMethod: "post",
        args: args,
        jwt: jwt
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
