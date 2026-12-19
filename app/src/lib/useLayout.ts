import { useWindowDimensions } from "react-native";

/** From this window width on (desktop browsers, iPad in landscape) the app uses a sidebar and wider pages. */
export const WIDE_MIN_WIDTH = 1000;

/** True when the window is wide enough for the desktop layout. Updates as the window is resized. */
export function useWide(): boolean {
  const { width } = useWindowDimensions();
  return width >= WIDE_MIN_WIDTH;
}
