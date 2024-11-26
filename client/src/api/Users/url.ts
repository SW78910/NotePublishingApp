import { VOneUrl } from "../baseUrl";


/*
The Url endpoints for the User API.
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
    public hardDelete: string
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
        this.hardDelete = this.base + "delete/hard/post"
        this.updateName = this.base + "update/name"
        this.getIndividual = this.base + "user/get"
    }
}
