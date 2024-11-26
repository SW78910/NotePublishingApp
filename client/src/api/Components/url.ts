import { VOneUrl } from "../baseUrl";


/*
The Url endpoints for the User API.

Attributes:
    base: The base url.
    create: The url for creating a user.
    login: The url for logging in a user.
    updateRole: The url for updating a user auth session role that is currently logged in.
    confirm: The url for confirming a user.
    passwordReset: The url for resetting a user's password.
    passwordResetRequest: The url for requesting a password reset for a user.
 */
export class ComponentUrl extends VOneUrl {

    public base: string
    public getAllConditions: string
    public getDeletedInSpace: string
    public getIndividual: string
    public getRecursive: string
    public transactionPost: string

    constructor() {
        super();
        this.base = this.defineRoot() + "/v1/components/";
        this.getAllConditions = this.base + "all/conditions/get"
        this.getDeletedInSpace = this.base + "deleted/space/get"
        this.getIndividual = this.base + "individual/get"
        this.getRecursive = this.base + "recursive/get"
        this.transactionPost = this.base + "transactions/post"
    }
}
