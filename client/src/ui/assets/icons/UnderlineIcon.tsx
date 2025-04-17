import { FaUnderline } from "react-icons/fa6";
import React from 'react';
import { IconProps } from './IconProps';


export const UnderlineIcon: React.FC<IconProps> = ({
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
      <FaUnderline size={size} color={color} />
    </i>
  );
};