import { ComponentsApiFactory } from "./componentsApiFactory";
import { UserApiFactory } from "./userApiFactory";


export class BaseApiFactory {    
    private static instance: BaseApiFactory;

    private constructor() {}

    public static getInstance(): BaseApiFactory {
        if (!BaseApiFactory.instance) {
            BaseApiFactory.instance = new BaseApiFactory();
        }
        return BaseApiFactory.instance;
    }

    public componentsApi(): ComponentsApiFactory {
        return ComponentsApiFactory.getInstance();
    }

    public userApi(): UserApiFactory {
        return UserApiFactory.getInstance();
    }
}