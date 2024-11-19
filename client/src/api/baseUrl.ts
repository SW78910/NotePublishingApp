/*
Configures the urls for the V0 API.
 */
export class VOneUrl {

    public base: string;

    /*
    The constructor sets the base url.
     */
    constructor() {
        this.base = this.defineRoot();
    }

    /*
    Defines the root url based on the hostname.

    Returns:
        The root url.
     */
    public defineRoot() {
        const hostname = window.location.hostname;

        if (hostname === "localhost" || hostname === "127.0.0.1") {
            return "http://0.0.0.0:5004";
        }
        // To do - use my real domain name in logic
        // else if (hostname.includes("freshcutswags")) {
        //     return "https://freshcutswags.com/";
        // }
        else {
            throw new Error("url not recognized.");
        }
    }
}
