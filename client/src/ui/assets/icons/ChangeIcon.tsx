import React from 'react';
import { TbSwitchHorizontal } from "react-icons/tb";
import { IconProps } from './IconProps';


export const ChangeIcon: React.FC<IconProps> = ({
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
      <TbSwitchHorizontal size={size} color={color} />
    </i>
  );
};
