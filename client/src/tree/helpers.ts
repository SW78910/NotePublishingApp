import { ComponentsRecordTable, RecordPointer } from "../schemas/recordMapSchemas"
import { RecordCache } from "../services/recordCache"


export function getChildType(table: ComponentsRecordTable): ComponentsRecordTable {
  switch (table) {
    case "block":
      return "block"
    case "card":
      return "block"
    case "page":
      return "card"
    case "space":
      return "page"
    case "site":
      return "space"
  }
}


export type breakPointOptions = "space" | "page" | "card" | undefined

export function quantifyBreakpoint(breakPoint: breakPointOptions): number {
  switch (breakPoint) {
    case "space":
      return 0
    case "page":
      return 1
    case "card":
      return 2
    case undefined:
      return 3
  }
}
