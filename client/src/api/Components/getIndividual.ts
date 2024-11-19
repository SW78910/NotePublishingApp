import { ComponentUrl } from "./url";
import { sleep } from "../../helpers/sleep"
import { ApiResponse, httpRequest, validateResponse, HttpRequestParams} from "../helpers"
import * as t from "../../helpers/dataTypes"
import { getJwt } from "../LocalStorage/localStorage"
import { GetIndividualOperation } from "../../transactions/transactionDefinitions"
import { TableToRecord, SpecificRecordMap } from "../../schemas/recordMapSchemas";


// Define endpoint input schema
type InputSchema = GetIndividualOperation


// Now define the endpoint output schema
type ComponentRecordTypes = "block" | "card" | "page" | "space" | "site"
type OutputSchema =  SpecificRecordMap<ComponentRecordTypes>


// Confirms a user
export async function getIndividual(args: InputSchema): Promise<ApiResponse<OutputSchema>> {
    const jwt = getJwt()
    if (!jwt) return { status: 500, body: { Error: "Endpoint not hit - no JWT found in localStorage to call endpoint with." }}

    const url = new ComponentUrl().getIndividual
    const params: HttpRequestParams = {
        url: url,
        httpMethod: "get",
        args: args,
        jwt: jwt
    }
    const result = await httpRequest(params)
    // await sleep(400)

    return result as ApiResponse<OutputSchema>
}
