import {EditorView} from "prosemirror-view"
import { EditorState } from "prosemirror-state";


export function createEditorView(
    hostDiv: HTMLElement,
    state: EditorState
): EditorView {
    const view = new EditorView(
        { mount: hostDiv },
        {
            state: state,
            editable: () => true,
            dispatchTransaction(transaction) {
                const newState = view.state.apply(transaction)
                view.updateState(newState)
            },
        }
    );

    return view;
};



