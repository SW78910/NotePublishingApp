import React, { useEffect, useState } from 'react';
import './CommandsList.css';


interface Item {
  title: string;
  command: (props: any) => void;
}

interface CommandsListProps {
  items: Item[];
  command: (item: Item) => void;
}

const CommandsList: React.FC<CommandsListProps> = ({ items, command }) => {
  const [selectedIndex, setSelectedIndex] = useState(0);

  useEffect(() => {
    setSelectedIndex(0);
  }, [items]);

  const upHandler = () => {
    setSelectedIndex((selectedIndex + items.length - 1) % items.length);
  };

  const downHandler = () => {
    setSelectedIndex((selectedIndex + 1) % items.length);
  };

  const enterHandler = () => {
    selectItem(selectedIndex);
  };

  const selectItem = (index: number) => {
    const item = items[index];
    if (item) command(item);
  };

  const onKeyDown = (event: React.KeyboardEvent) => {
    if (event.key === 'ArrowUp') {
      upHandler();
      return true;
    }

    if (event.key === 'ArrowDown') {
      downHandler();
      return true;
    }

    if (event.key === 'Enter') {
      enterHandler();
      return true;
    }

    return false;
  };

  return (
    <div className="dropdown-menu" onKeyDown={onKeyDown}>
      {items.length ? (
        items.map((item, index) => (
          <button
            key={item.title}
            className={selectedIndex === index ? 'is-selected' : ''}
            onClick={() => selectItem(index)}
          >
            {item.title}
          </button>
        ))
      ) : (
        <div className="item">No result</div>
      )}
    </div>
  );
};

export default CommandsList;
