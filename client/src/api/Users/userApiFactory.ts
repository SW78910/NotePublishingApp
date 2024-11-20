import { confirmUser, ConfirmUserFunction } from "./confirm";
import { createUser, CreateUserFunction } from "./create";
import { getIndividualUser, GetIndividualUserFunction } from "./getIndividual";
import { login, LoginFunction } from "./login";
import { passwordReset, PasswordResetFunction } from "./passwordReset";
import { passwordResetRequest, PasswordResetRequestFunction } from "./passwordResetRequest";
import { refreshToken, RefreshTokenFunction } from "./refreshToken";
import { softDeleteUser, SoftDeleteUserFunction } from "./softDelete";
import { updateNameUser, UpdateNameUserFunction } from "./updateName";

// Define types of UserApiFunctions
type FunctionTypeMapper = {
  createUser: CreateUserFunction
  confirmUser: ConfirmUserFunction
  getIndividualUser: GetIndividualUserFunction
  login: LoginFunction
  passwordReset: PasswordResetFunction
  passwordResetRequest: PasswordResetRequestFunction
  refreshToken: RefreshTokenFunction
  softDeleteUser: SoftDeleteUserFunction
  updateNameUser: UpdateNameUserFunction
};

type UserFunctionTypes = keyof FunctionTypeMapper

export class UserFunctionFactory {
  // The key in userFunctions is tied to the type of it's equivalent function
  private static userFunctions: FunctionTypeMapper = {
    createUser: createUser,
    confirmUser: confirmUser,
    getIndividualUser: getIndividualUser,
    login: login,
    passwordReset: passwordReset,
    passwordResetRequest: passwordResetRequest,
    refreshToken: refreshToken,
    softDeleteUser: softDeleteUser,
    updateNameUser: updateNameUser,
  };

  // Use the key to retrieve the corresponding function and return it
  static getFunction<T extends UserFunctionTypes>(key: T): FunctionTypeMapper[T] {
    const func = this.userFunctions[key];
    if (!func) {
      throw new Error(`User function not found for key: ${key}`);
    }
    return func // This will now return the correct function type
  }
}
