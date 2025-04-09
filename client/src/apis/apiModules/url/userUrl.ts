import { VOneUrl } from "./baseUrl";


/*
The Url endpoints for the User API.
*/
export class UserUrl extends VOneUrl {

    public base: string
    public createUser: string
    public loginUser: string
    public confirmUser: string
    public passwordReset: string
    public passwordResetRequest: string
    public refreshToken: string
    public softDeleteUser: string
    public hardDeleteUser: string
    public updateName: string
    public getIndividualUser: string

    constructor() {
        super();
        this.base = this.defineRoot() + "/v1/auth/";
        this.createUser = this.base + "create/post";
        this.loginUser = this.base + "login/get";
        this.confirmUser = this.base + "confirm/post";
        this.passwordReset = this.base + "password/reset/post";
        this.passwordResetRequest = this.base + "password/reset/request/post";
        this.refreshToken = this.base + "token-refresh/post"
        this.softDeleteUser = this.base + "delete/soft/post"
        this.hardDeleteUser = this.base + "delete/hard/post"
        this.updateName = this.base + "update/name"
        this.getIndividualUser = this.base + "user/get"
    }
}
