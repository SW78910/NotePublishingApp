import { ComponentFunctionFactory } from "./Components/componentsApIFactory"
import { UserFunctionFactory } from "./Users/userApiFactory"

// Define types of all available functions
type ApiFunctions = UserFunctionFactory["userFunctions"] & ComponentFunctionFactory["componentFunctions"]

export class ApiFactory {
    public functions: ApiFunctions
  
    constructor() {
      this.functions = {
        ...new UserFunctionFactory().userFunctions,
        ...new ComponentFunctionFactory().componentFunctions,
      };
    }
  }

