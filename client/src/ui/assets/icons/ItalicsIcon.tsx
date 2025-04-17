import React from 'react';
import { LuItalic } from "react-icons/lu";
import { IconProps } from './IconProps';


export const ItalicsIcon: React.FC<IconProps> = ({
  size = 16,
  color = 'black',
  style,
  ...htmlProps
}) => {
  // We spread all HTML props onto the wrapper <i>,
  // then render the actual <svg> inside via react‑icons.
  return (
    <i
      {...htmlProps}
      style={{ display: 'inline-flex', ...style }}
    >
      <LuItalic size={size} color={color} />
    </i>
  );
};
