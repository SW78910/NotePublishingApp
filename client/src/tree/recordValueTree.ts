import { start } from "repl"
import { RecordPointer, ComponentsRecordTable, RecordWithTable } from "../schemas/recordMapSchemas"
import { ClientEnvironment } from "../services/clientEnvironment"
import { RecordCache } from "../services/recordCache"
import { RecordStorage } from "../services/recordStorage"
import { getChildType } from "./helpers"
import { BreakPointOptions } from "./helpers"


class RecordWithTableTreeNode {
    recordWithTable: RecordWithTable<ComponentsRecordTable>
    parent: RecordWithTableTreeNode | null
    children: RecordWithTableTreeNode[]

    constructor(recordWithTable: RecordWithTable<ComponentsRecordTable>, parent: RecordWithTableTreeNode | null = null) {
        this.recordWithTable = recordWithTable
        this.parent = parent
        this.children = []
    }

    addChild(child: RecordWithTableTreeNode): void {
        child.parent = this
        this.children.push(child)
    }
}


type BreakPointModels = "space" | "page" | "card"

function testBreakPoint(startPoint: ComponentsRecordTable, breakPoint: BreakPointModels): void {
    const hierarchy = ["site", "space", "page", "card", "block"]
    const startIndex = hierarchy.indexOf(startPoint)
    const breakIndex = hierarchy.indexOf(breakPoint)

    if (breakIndex < startIndex) {
        throw new Error("breakPoint cannot be higher than startPoint in the component hierarchy.")
    }

    return
}


export class RecordWithTableTree {
    root: RecordWithTableTreeNode
    breakPoint?: BreakPointOptions

    constructor(recordWithTable: RecordWithTable<ComponentsRecordTable>, breakPoint?: BreakPointOptions) {
        this.root = new RecordWithTableTreeNode(recordWithTable, null)
        if (breakPoint) {
            testBreakPoint(recordWithTable.table, breakPoint)
        }
        this.breakPoint = breakPoint
    }

    static async init(recordStorage: RecordStorage, startPointer: RecordPointer<ComponentsRecordTable>, breakPoint?: BreakPointOptions): Promise<RecordWithTableTree> {
        const record = await recordStorage.getRecord(startPointer)
        const recordWithTable = { table: startPointer.table, uuid: startPointer.uuid, record: record } as RecordWithTable<ComponentsRecordTable>
        const tree = new RecordWithTableTree(recordWithTable, breakPoint)

        return tree
    }

    async populateTreeDown(recordStorage: RecordStorage, node: RecordWithTableTreeNode = this.root): Promise<RecordWithTableTreeNode> {
        if (this.breakPoint) {
            if (node.recordWithTable.table === this.breakPoint) return node
        }
        const childRecords = await recordStorage.getChildren(node.recordWithTable.uuid)

        for (const childRecord of childRecords) {
            const childNode = new RecordWithTableTreeNode(childRecord, node)
            node.addChild(childNode)
            await this.populateTreeDown(recordStorage, childNode)
        }

        return node
    }

    generateRecordsFromTreeDown(): RecordPointer<ComponentsRecordTable>[] {
        const records: RecordWithTable<ComponentsRecordTable>[] = []

        const traverse = (node: RecordWithTableTreeNode) => {
            records.push(node.recordWithTable)
            for (const child of node.children) {
                traverse(child)
            }
        };

        traverse(this.root)
        return records
    }
}

