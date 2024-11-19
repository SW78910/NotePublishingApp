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
export class UserUrl extends VOneUrl {

    public base: string
    public create: string
    public login: string
    public confirm: string
    public passwordReset: string
    public passwordResetRequest: string
    public refreshToken: string
    public softDelete: string
    public updateName: string
    public getIndividual: string

    constructor() {
        super();
        this.base = this.defineRoot() + "/v1/auth/";
        this.create = this.base + "create/post";
        this.login = this.base + "login/get";
        this.confirm = this.base + "confirm/post";
        this.passwordReset = this.base + "password/reset/post";
        this.passwordResetRequest = this.base + "password/reset/request/post";
        this.refreshToken = this.base + "token-refresh/post"
        this.softDelete = this.base + "delete/soft/post"
        this.updateName = this.base + "update/name"
        this.getIndividual = this.base + "user/get"
    }
}
