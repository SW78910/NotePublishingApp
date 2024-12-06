import { RecordPointer, RecordValue, ComponentsRecordTable } from "../schemas/recordMapSchemas"
import { ClientEnvironment } from "../services/clientEnvironment"
import { RecordCache } from "../services/recordCache"
import { RecordStorage } from "../services/recordStorage"
import { getChildType } from "./helpers"

// Represents a single node in the tree
class RecordValueTreeNode {
    recordValue: RecordValue<ComponentsRecordTable>
    parent: RecordValueTreeNode | null
    children: RecordValueTreeNode[]

    constructor(recordValue: RecordValue<ComponentsRecordTable>, parent: RecordValueTreeNode | null = null) {
        this.recordValue = recordValue
        this.parent = parent
        this.children = []
    }

    addChild(child: RecordValueTreeNode): void {
        child.parent = this
        this.children.push(child)
    }
}

type BreakpointOptions = "space" | "page" | "card"

// Validate the hierarchy between startPoint and breakPoint
function testBreakPoint(startPoint: ComponentsRecordTable, breakPoint: BreakpointOptions): void {
    const hierarchy = ["site", "space", "page", "card", "block"]
    const startIndex = hierarchy.indexOf(startPoint)
    const breakIndex = hierarchy.indexOf(breakPoint)

    if (breakIndex < startIndex) {
        throw new Error("breakPoint cannot be higher than startPoint in the component hierarchy.")
    }

    return
}

// Represents the full tree with its root and traversal methods
export class RecordValueTree {
    root: RecordValueTreeNode
    breakPoint?: BreakpointOptions

    constructor(rootPointer: RecordPointer<ComponentsRecordTable>, breakPoint?: BreakpointOptions) {
        this.root = new RecordValueTreeNode(rootPointer, null)
        if (breakPoint) {
            testBreakPoint(rootPointer.table, breakPoint)
        }
        this.breakPoint = breakPoint
    }

    // Recursive method to populate the tree down to a given depth
    async populateTreeDown(recordStorage: RecordStorage, node: RecordValueTreeNode = this.root, depth: ComponentsRecordTable): Promise<RecordValueTreeNode> {
        if (this.breakPoint && depth === this.breakPoint) return node

        const childRecords = await recordStorage.getChildren(node.recordValue.uuid)
        const newDepth = getChildType(depth)

        for (const childRecord of childRecords) {
            const childNode = new RecordValueTreeNode(childRecord, node)
            node.addChild(childNode)
            this.populateTreeDown(recordStorage, childNode, newDepth)
        }

        return node
    }

    // Example of generating a flat list of pointers in the tree
    generatePointersFromTreeDown(): RecordPointer<ComponentsRecordTable>[] {
        const pointers: RecordPointer<ComponentsRecordTable>[] = []

        const traverse = (node: RecordValueTreeNode) => {
            pointers.push(node.recordValue)
            for (const child of node.children) {
                traverse(child)
            }
        };

        traverse(this.root)
        return pointers
    }
}

