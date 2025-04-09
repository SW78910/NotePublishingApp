import * as z from 'zod';

// User data type
const UserDataSchema = z.object({
    jwt: z.string(),
    siteUuid: z.string().uuid()
})
export type UserData = z.infer<typeof UserDataSchema>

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
const UpdateUserDataParamsSchema = z.object({
  jwt: z.string().optional(),
  siteUuid: z.string().uuid().optional()
})
export type UpdateUserDataParams = z.infer<typeof UpdateUserDataParamsSchema>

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





