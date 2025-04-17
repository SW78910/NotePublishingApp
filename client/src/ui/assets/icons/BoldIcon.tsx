import React from 'react';
import { AiOutlineBold } from "react-icons/ai";
import { IconProps } from './IconProps';


export const BoldIcon: React.FC<IconProps> = ({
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
      <AiOutlineBold size={size} color={color} />
    </i>
  );
};
