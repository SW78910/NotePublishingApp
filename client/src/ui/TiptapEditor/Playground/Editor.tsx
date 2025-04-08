import React, { useEffect } from 'react';
import { useEditor, EditorContent } from '@tiptap/react';
import StarterKit from '@tiptap/starter-kit';
import CommandsExtension from './extensions/commands-extension';
import suggestion from './extensions/suggestion';

import './styles/editor.css';

const Editor: React.FC = () => {
  const editor = useEditor({
    extensions: [
      StarterKit,
      CommandsExtension.configure({ suggestion }),
    ],
    content: `
      <p>Type a slash</p>
      <p></p>
      <p></p>
    `,
  });

  useEffect(() => {
    return () => {
      editor?.destroy();
    };
  }, [editor]);

  if (!editor) return null;

  return (
    <div className="tiptap">
      <EditorContent editor={editor} />
    </div>
  );
};

export default Editor;
