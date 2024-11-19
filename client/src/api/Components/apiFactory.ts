import { ComponentPostOperations, 
         Operations,
         GetRecursiveOperation,
         GetIndividualOperation,
         GetDeletedOperation
} from "../../transactions/definitions"
import { RecordMap, RecordTable , SpecificRecordMap, TableToRecord} from "../../schemas/recordMapSchemas"
import * as t from "../../helpers/dataTypes"

// Component Endpoint Definitions
export type ComponentRecordTypes = "block" | "card" | "page" | "space" | "site"
export type UserRecordType = "user"

export type TransactionPostInput = Operations[]
export type TransactionPostOutput = { txId: boolean }

export type GetIndividualInput = GetIndividualOperation
export type GetIndividualOutput = SpecificRecordMap<ComponentRecordTypes>

export type GetRecursiveInput = GetRecursiveOperation
export type GetRecursiveOutput = SpecificRecordMap<ComponentRecordTypes>

export type GetDeletedInput = GetDeletedOperation
export type GetDeletedArrayItem<T extends ComponentRecordTypes = ComponentRecordTypes> = {
	[K in T]: {
        parent_title: string,
		[uuid: string]: TableToRecord[K] | undefined
	}
}
export type GetDeletedOutput = GetDeletedArrayItem[]

// User Endpoint Definitions
// Get Individual User
export type GetIndividualUserInput = {}
export const GetIndividualUserOutputSchema = t.object({
    name: t.string,
    email: t.email
})
export type GetIndividualUserOutput = t.Infer<typeof GetIndividualUserOutputSchema>

// Password Reset Request
export const PasswordResetRequestOutputSchema = t.object({
    email: t.email
})
export type PasswordResetRequestInput = t.Infer<typeof PasswordResetRequestOutputSchema>
export type PasswordResetRequestOutput = {}

// Password Reset
export const PasswordResetInputSchema = t.object({
    unique_id: t.string,
    password: t.string
})
export type PasswordResetInput = t.Infer<typeof PasswordResetInputSchema>
export type PasswordResetOutput = {}



