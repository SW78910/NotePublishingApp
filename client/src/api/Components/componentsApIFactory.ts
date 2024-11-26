import { getDeletedInSpace, GetDeletedInSpaceFunction } from "./getDeletedInSpace";
import { getAllConditions, GetAllConditionsFunction } from "./getAllConditions";
import { getIndividual, GetIndividualFunction } from "./getIndividual";
import { getRecursive, GetRecursiveFunction } from "./getRecursive";
import { transactionPost, TransactionPostFunction } from "./transactionPost";

// Define types of Component API Functions
type FunctionTypeMapper = {
  getDeletedInSpace: GetDeletedInSpaceFunction;
  getAllConditions: GetAllConditionsFunction;
  getIndividual: GetIndividualFunction;
  getRecursive: GetRecursiveFunction;
  transactionPost: TransactionPostFunction;
};

type ComponentFunctionTypes = keyof FunctionTypeMapper;

export class ComponentFunctionFactory {
  // The key in componentFunctions is tied to the type of its equivalent function
  public componentFunctions: FunctionTypeMapper = {
    getDeletedInSpace: getDeletedInSpace,
    getAllConditions: getAllConditions,
    getIndividual: getIndividual,
    getRecursive: getRecursive,
    transactionPost: transactionPost,
  };

  // Use the key to retrieve the corresponding function and return it
  getFunction<T extends ComponentFunctionTypes>(key: T): FunctionTypeMapper[T] {
    const func = this.componentFunctions[key];
    if (!func) {
      throw new Error(`Component function not found for key: ${key}`);
    }
    return func; // This will now return the correct function instance
  }
}
