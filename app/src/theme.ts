import { Platform } from "react-native";

/**
 * "Hatıra Albümü": the app looks like a family photo album kept on warm paper.
 * The deep green of the first design stays as the main colour; apricot and honey add warmth.
 * Text colours keep at least 4.5:1 contrast on the paper and card backgrounds.
 */
export const colors = {
  background: "#F6F1E8",
  paperDeep: "#EFE7D9",
  surface: "#FFFCF7",
  primary: "#356D65",
  primaryPressed: "#2B5952",
  primaryDeep: "#1F4540",
  soft: "#DDECE5",
  softPressed: "#CFE3DA",
  ink: "#243B37",
  muted: "#5B6662",
  border: "#E4DACA",
  accent: "#C8673D",
  accentPressed: "#B05731",
  accentSoft: "#F8E3D6",
  honey: "#E8B04B",
  honeySoft: "#FBEFD3",
  cream: "#FFF6E6",
  warning: "#8A5A00",
  warningSoft: "#FBEFD3",
  danger: "#A23B2F",
  dangerSoft: "#F8E1DD",
  white: "#FFFFFF",
  tape: "rgba(232, 176, 75, 0.55)",
} as const;

/**
 * Per category: text and soft background for tags, and two colours for the painted
 * stand-in shown when a memory has no photo yet.
 */
export const categoryTint = {
  FAMILY: { fg: "#2F6A61", bg: "#DDECE5", art: ["#A8CDBF", "#356D65"] as const },
  CAREER: { fg: "#3D5F80", bg: "#E0E9F2", art: ["#B7CDE0", "#46698C"] as const },
  HOBBY: { fg: "#734B86", bg: "#EFE4F2", art: ["#DBC3E3", "#7E5A93"] as const },
  TRAVEL: { fg: "#1F6874", bg: "#D8EEF0", art: ["#A9D9DE", "#2B7F8C"] as const },
  FOOD: { fg: "#9E4F2A", bg: "#F8E3D6", art: ["#F4C09E", "#C0643A"] as const },
  OTHER: { fg: "#6B5733", bg: "#F1EADB", art: ["#E6D7B3", "#9C8358"] as const },
} as const;

export const gradients = {
  /** The "Birlikte" view: a calm evening green that lets photos stand out. */
  evening: ["#1D3F3A", "#2A5750"] as const,
};

/** A serif face for titles and memory text: it reads like a written album, not a form. */
export const serif = Platform.select({ ios: "Georgia", android: "serif", default: "Georgia, 'Times New Roman', serif" });

export const spacing = { xs: 4, sm: 8, md: 16, lg: 24, xl: 32 } as const;

export const radius = { sm: 12, md: 18, lg: 24, xl: 32, pill: 999 } as const;

/** Body text is at least 18 px so caregivers and older readers can read it comfortably. */
export const type = {
  display: { fontFamily: serif, fontSize: 34, lineHeight: 42, fontWeight: "700" as const },
  title: { fontFamily: serif, fontSize: 28, lineHeight: 36, fontWeight: "700" as const },
  heading: { fontFamily: serif, fontSize: 22, lineHeight: 29, fontWeight: "700" as const },
  body: { fontSize: 18, lineHeight: 27 },
  label: { fontSize: 17, lineHeight: 24, fontWeight: "600" as const },
  small: { fontSize: 15, lineHeight: 21 },
  eyebrow: { fontSize: 14, lineHeight: 18, fontWeight: "700" as const, letterSpacing: 1.2 },
} as const;

export const shadow = {
  shadowColor: "#5A4A2E",
  shadowOpacity: 0.1,
  shadowRadius: 14,
  shadowOffset: { width: 0, height: 6 },
  elevation: 3,
} as const;

export const shadowSoft = {
  shadowColor: "#5A4A2E",
  shadowOpacity: 0.06,
  shadowRadius: 8,
  shadowOffset: { width: 0, height: 3 },
  elevation: 1,
} as const;

/** Minimum touch target, in points. */
export const TOUCH = 52;
