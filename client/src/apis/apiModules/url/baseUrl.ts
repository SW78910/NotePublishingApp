/**
 * Configures the URLs for the V0 API.
 */
export class VOneUrl {

    public base: string;

    /**
     * Instantiates the VOneUrl class and initializes the base URL.
     */
    constructor() {
        this.base = this.defineRoot();
    }

    /**
     * Determines the root URL based on the environment configuration.
     */
    public defineRoot() {
        if (typeof process.env.BASE_BACKEND_URL === "string" && process.env.BASE_BACKEND_URL !== "") {
            return process.env.BASE_BACKEND_URL;
        } else {
            return "http://0.0.0.0:5004";
        }
    }
}
