import { VOneUrl } from "../baseUrl";


/*
The Url endpoints for the Component API.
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
