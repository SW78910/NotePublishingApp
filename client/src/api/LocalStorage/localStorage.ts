// User data type
export type UserData = {
    jwt: string
}

// Set the user data in local storage
export function setUserData(userData: UserData): void {
    localStorage.setItem('userData', JSON.stringify(userData));
}

// Gets the user data from local storage
export function getUserData(): UserData | null {
    const userData = localStorage.getItem('userData');

    if (!userData) {
        return null;
    }
    
    try {
        return JSON.parse(userData)
    } catch (error) {
        console.error('Error parsing user data from local storage:', error);
        return null;
    }
}

// Updating the user data in local storage
export function updateUserData(jwt: string): void {
    let userData = getUserData();
    if (!userData) {
        console.log('No user session data found in localStorage');
    }
    else {
        userData.jwt = jwt
        setUserData(userData)
    }
}

// Get JWT
export function getJwt(): string | null {
    const unwrappedUserData = getUserData();
    if (!unwrappedUserData) {
        return null;
    }

    return unwrappedUserData.jwt
}





