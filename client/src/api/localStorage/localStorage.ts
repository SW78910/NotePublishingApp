import * as t from "../../helpers/dataHelpers/dataTypes"


// User data type
const UserDataSchema = t.object({
    jwt: t.string,
    siteUuid: t.uuid
})
export type UserData = t.Infer<typeof UserDataSchema>

// Set the user data in local storage
export function setUserData(userData: UserData): void {
    localStorage.setItem('userData', JSON.stringify(userData))
}

// Gets the user data from local storage
export function getUserData(): UserData | null {
    const userData = localStorage.getItem('userData')

    if (!userData) {
        return null;
    }
    
    try {
        return JSON.parse(userData)
    } catch (error) {
        console.error('Error parsing user data from local storage:', error)
        return null
    }
}

// Type for updating the user data
const UpdateUserDataParamsSchema = t.object({
  jwt: t.optional(t.string),
  siteUuid: t.optional(t.uuid)
})
export type UpdateUserDataParams = t.Infer<typeof UpdateUserDataParamsSchema>

// Updating the user data in local storage
export function updateUserData(params: UpdateUserDataParams): void {
    let oldUserData = getUserData()
    
    if (!oldUserData) {
        console.log('No user session data found in localStorage')
        return
    } else {
        if (params.jwt) {
            oldUserData.jwt = params.jwt
        } else if (params.siteUuid) {
            oldUserData.siteUuid = params.siteUuid
        }
    }

    setUserData(oldUserData)
}

// Get JWT
export function getJwt(): string | null {
    const unwrappedUserData = getUserData()
    if (!unwrappedUserData) {
        return null
    }

    return unwrappedUserData.jwt
}

// Get site_uuid
export function getSiteUuid(): string | null {
    const unwrappedUserData = getUserData()
    if (!unwrappedUserData) {
        return null
    }

    return unwrappedUserData.siteUuid
}





