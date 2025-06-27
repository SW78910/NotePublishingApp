import React, { useEffect, useLayoutEffect, useRef } from "react";
import { useInitialEditorState }  from "../editorState";  
import { createEditorView } from "../editorView";
import { EditorView } from "prosemirror-view";
import "prosemirror-view/style/prosemirror.css";


export const PmEditor: React.FC = () => {
	const divRef = useRef<HTMLDivElement | null>(null);
	const viewRef = useRef<EditorView | null>(null);
	const state = useInitialEditorState();

	useLayoutEffect(() => {
		if (!divRef.current) throw new Error("Editor div did not render");

		const view = createEditorView(
			divRef.current,
			state
		);

		viewRef.current = view;
		return () => viewRef.current?.destroy();
	}, []);

	return (
		<div
			ref={divRef}       
			className="pm-editor-view"
			style={{ minHeight: "128px", border: "1px solid #000000", padding: 8, width: "100%" }}
		/>
	);
};
