import { ComponentFunctionFactory } from "./Components/componentsApIFactory"
import { UserFunctionFactory } from "./Users/userApiFactory"


// Define types of UserApiFunctions
type FactoryTypeMapper = {
    userFactory: UserFunctionFactory
    componentFactory: ComponentFunctionFactory
}

type FactoryTypes = keyof FactoryTypeMapper


// Factory class
export class ApiFactory {
    // So calling createUser (for example) in the factory really calls the function mapper 
    // createUser key which returns the function
    private static factoryTypes: FactoryTypeMapper = {
        userFactory: UserFunctionFactory,
        componentFactory: ComponentFunctionFactory
    }

    static getFactory<T extends FactoryTypes>(factory: T): FactoryTypeMapper[T] {
        const func = this.factoryTypes[factory]
        if (!func) {
        throw new Error(`Factory not found for factory: ${factory}`)
        }
        
        return func
    }
}