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


type depthCheckOptions = "space" | "page" | "card" | "block"

export function getParentType(table: depthCheckOptions): ComponentsRecordTable {
    switch (table) {
      case "block":
        return "card"
      case "card":
        return "page"
      case "page":
        return "space"
      case "space":
        return "site"
    }
}

export function testComponentPresence(
    recordCache: RecordCache,
    startPointer: RecordPointer<ComponentsRecordTable>,
    depth: ComponentsRecordTable,
    depthToCheck: depthCheckOptions
): boolean {
    const childPointers = recordCache.getChildren(startPointer.uuid).childRecordPointers
    const newDepth = getChildType(startPointer.table)

    if (depth === getParentType(depthToCheck))
        return childPointers.length > 0

    for (const childPointer of childPointers)
        if (testComponentPresence(recordCache, childPointer, newDepth, depthToCheck))
            return true

    return false
}

