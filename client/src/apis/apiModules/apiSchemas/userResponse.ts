import { UserEndpointTypes, UserEndpointTypeMap, UserEndpointOutputTypes } from "./userSchemas";


type ErrorResponseOptions = {
    code: 1;
    type: null;
    errorMessage: string;
    response: null;
};


type SuccessResponseOptions<T extends UserEndpointTypes> = {
    code: 0;    
    type: T;
    errorMessage: null;
    response: UserEndpointTypeMap[T][1];
};


export class UserResponse<T extends UserEndpointTypes> {
  public readonly code: 0 | 1;
  public readonly type: T | null;
  public readonly errorMessage: string | null;
  public readonly response: UserEndpointTypeMap[T][1] | null;

  constructor(options: SuccessResponseOptions<T> | ErrorResponseOptions) {
    this.code = options.code;
    this.type = options.type;
    this.errorMessage = options.errorMessage;
    this.response = options.response;
  }
}
