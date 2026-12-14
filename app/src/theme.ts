import { Platform } from "react-native";

/** Design tokens for the "Modern Care" look: calm green, high contrast, large type. */
export const colors = {
  background: "#F8FAF9",
  surface: "#FFFFFF",
  primary: "#356D65",
  primaryPressed: "#2B5952",
  soft: "#DDECE5",
  softPressed: "#CFE3DA",
  ink: "#243B37",
  muted: "#55706A",
  border: "#D3E2DB",
  warning: "#8A5A00",
  warningSoft: "#FBF0D9",
  danger: "#A23B2F",
  dangerSoft: "#F8E1DD",
  white: "#FFFFFF",
} as const;

/** Gentle accent per memory category, kept dark-on-light for contrast. */
export const categoryTint = {
  FAMILY: { fg: "#356D65", bg: "#DDECE5" },
  CAREER: { fg: "#3F6283", bg: "#E1EAF3" },
  HOBBY: { fg: "#6E5791", bg: "#ECE6F4" },
  TRAVEL: { fg: "#22717F", bg: "#D9EEF1" },
  FOOD: { fg: "#9A5A33", bg: "#F6E8DD" },
  OTHER: { fg: "#55665F", bg: "#E7ECEA" },
} as const;

/** Hero gradient on the home screen and the calm background of the "Birlikte" view. */
export const gradients = {
  hero: ["#356D65", "#4F8C80"] as const,
  calm: ["#F8FAF9", "#E6F1EC"] as const,
};

/** A serif face for memory text and questions: it reads like a handwritten note, not an interface. */
export const serif = Platform.select({ ios: "Georgia", android: "serif", default: "Georgia, 'Times New Roman', serif" });

export const spacing = { xs: 4, sm: 8, md: 16, lg: 24, xl: 32 } as const;

export const radius = { sm: 12, md: 18, lg: 24, pill: 999 } as const;

/** Body text is at least 18 px so caregivers and older readers can read it comfortably. */
export const type = {
  display: { fontSize: 32, lineHeight: 40, fontWeight: "700" as const },
  title: { fontSize: 26, lineHeight: 34, fontWeight: "700" as const },
  heading: { fontSize: 21, lineHeight: 28, fontWeight: "700" as const },
  body: { fontSize: 18, lineHeight: 27 },
  label: { fontSize: 17, lineHeight: 24, fontWeight: "600" as const },
  small: { fontSize: 15, lineHeight: 21 },
} as const;

export const shadow = {
  shadowColor: "#243B37",
  shadowOpacity: 0.08,
  shadowRadius: 12,
  shadowOffset: { width: 0, height: 4 },
  elevation: 2,
} as const;

/** Minimum touch target, in points. */
export const TOUCH = 52;
