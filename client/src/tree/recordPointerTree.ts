import { RecordPointer, ComponentsRecordTable } from "../schemas/recordMapSchemas"
import { ClientEnvironment } from "../services/clientEnvironment"
import { RecordCache } from "../services/recordCache"
import { getChildType } from "./helpers"


// The looping mechanism in the recursive populateTreeDown function relies on the structure of the recursion and the behavior of the for loop 
// to traverse and build the tree. For each child node, the function creates a new RecordPointerTreeNode, adds it to the parent node's children array, and 
// makes a recursive call to populate that child's subtree. The recursive call processes all descendants of the child node down to the specified 
// depth and then returns the processed node. However, the return value of the recursive call is not explicitly used by the loop—it is simply 
// propagated back up the stack as the recursion unwinds.

// This mechanism works because the recursion builds the tree dynamically through side effects. Each recursive call modifies the children array 
// of the current node to include its fully populated child nodes. The loop continues to the next child automatically because the recursive call 
// completes and returns control to the caller. Once all children are processed, the current node is returned to the previous level in the recursion 
// stack, allowing the parent to resume its processing. Ultimately, the topmost call (starting at the root) returns the fully constructed tree to the 
// original caller.

// Represents a single node in the tree
class RecordPointerTreeNode {
    recordPointer: RecordPointer<ComponentsRecordTable>
    parent: RecordPointerTreeNode | null
    children: RecordPointerTreeNode[]

    constructor(recordPointer: RecordPointer<ComponentsRecordTable>, parent: RecordPointerTreeNode | null = null) {
        this.recordPointer = recordPointer
        this.parent = parent
        this.children = []
    }

    addChild(child: RecordPointerTreeNode): void {
        child.parent = this
        this.children.push(child)
    }

    addParent(parent: RecordPointerTreeNode): void {
        this.parent = parent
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

// Represents the full tree with its root and traversal methods - beauty of it is it always exposes
// the highest/parent/root node for you when you access an instance of the tree
export class RecordPointerTree {
    root: RecordPointerTreeNode
    breakPoint?: BreakpointOptions

    constructor(rootPointer: RecordPointer<ComponentsRecordTable>, breakPoint?: BreakpointOptions) {
        this.root = new RecordPointerTreeNode(rootPointer, null)
        if (breakPoint) {
            testBreakPoint(rootPointer.table, breakPoint)
        }
        this.breakPoint = breakPoint
    }

    // Recursive method to populate the tree down to a given depth
    populateTreeDown(recordCache: RecordCache, node: RecordPointerTreeNode = this.root): RecordPointerTreeNode {
        if (this.breakPoint && node.recordPointer.table === this.breakPoint) return node
        const childrenPointers = recordCache.getChildren(node.recordPointer.uuid).childRecordPointers

        for (const childPointer of childrenPointers) {
            const childNode = new RecordPointerTreeNode(childPointer, node)
            node.addChild(childNode);
            this.populateTreeDown(recordCache, childNode)
        }

        return node
    }

    // Example of generating a flat list of pointers in the tree
    generatePointersFromTreeDown(): RecordPointer<ComponentsRecordTable>[] {
        const pointers: RecordPointer<ComponentsRecordTable>[] = []

        const traverse = (node: RecordPointerTreeNode) => {
            pointers.push(node.recordPointer)
            for (const child of node.children) {
                traverse(child)
            }
        };

        traverse(this.root)
        return pointers
    }

    // Recursive method to populate the tree up to a given depth
    populateTreeUp(recordCache: RecordCache, node: RecordPointerTreeNode = this.root): RecordPointerTreeNode {
        const parentPointer = recordCache.getParent(node.recordPointer.uuid).parentRecordPointer
        if (!parentPointer) return node
        const parentNode = new RecordPointerTreeNode(parentPointer)

        node.addParent(parentNode);
        this.populateTreeDown(recordCache, parentNode)

        return node
    }

    // Example of generating a flat list representing the ancestry tree
    // We reverse the array order as when we create the tree up, the tree
    // starts at the lowest level node - the most child node you started with
    generatePointersFromTreeUp(): RecordPointer<ComponentsRecordTable>[] {
        const pointers: RecordPointer<ComponentsRecordTable>[] = []

        const traverse = (node: RecordPointerTreeNode) => {
            pointers.push(node.recordPointer)
            if (!node.parent) return
            traverse(node.parent)
        };

        traverse(this.root)
        return pointers.reverse()
    }
}

