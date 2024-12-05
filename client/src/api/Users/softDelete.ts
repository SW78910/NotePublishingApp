import { UserUrl } from "./url";
import { sleep } from "../../helpers/logicHelpers/sleep"
import { ApiResponse, httpRequest, validateResponse, HttpRequestParams, ApiFunctionNoInput} from "../helpers"
import * as t from "../../helpers/dataHelpers/dataTypes"
import { getJwt } from "../localStorage/localStorage"


// Define endpoint output schema
const outputSchema = t.object({
    id: t.number,
    deleted: t.boolean
});
type OutputSchema = t.Infer<typeof outputSchema>


// Type for the softDeleteUser function
export type SoftDeleteUserFunction = ApiFunctionNoInput<OutputSchema>


// Confirms a user
export async function softDeleteUser(): Promise<ApiResponse<OutputSchema>> {
    const jwt = getJwt()
    if (!jwt) return { status: 500, body: { Error: "Endpoint not hit - no JWT found in localStorage to call endpoint with." }}

    const url = new UserUrl().softDelete
    const params: HttpRequestParams = {
        url: url,
        httpMethod: "post",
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
