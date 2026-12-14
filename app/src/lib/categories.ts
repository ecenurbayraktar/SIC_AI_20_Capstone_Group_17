import type { ComponentProps } from "react";
import type { Ionicons } from "@expo/vector-icons";
import type { ApprovalStatus, IneligibleReason, Label } from "../api/types";

type IconName = ComponentProps<typeof Ionicons>["name"];

export const LABELS: Label[] = ["FAMILY", "CAREER", "HOBBY", "TRAVEL", "FOOD", "OTHER"];

export const CATEGORY: Record<Label, { name: string; icon: IconName }> = {
  FAMILY: { name: "Aile", icon: "people-outline" },
  CAREER: { name: "İş hayatı", icon: "briefcase-outline" },
  HOBBY: { name: "Hobi", icon: "color-palette-outline" },
  TRAVEL: { name: "Seyahat", icon: "boat-outline" },
  FOOD: { name: "Yemek", icon: "restaurant-outline" },
  OTHER: { name: "Diğer", icon: "ellipsis-horizontal-circle-outline" },
};

export const APPROVAL: Record<ApprovalStatus, string> = {
  pending: "Onay bekliyor",
  approved: "Onaylı",
  rejected: "Kullanılmıyor",
};

export const INELIGIBLE: Record<IneligibleReason, string> = {
  not_approved: "Anı henüz onaylanmadı.",
  sensitive: "Anı hassas olarak işaretli.",
  excluded_topic: "Anı, kaçınılacak konulardan birini içeriyor.",
  category_mismatch: "Anı bu kategoride değil.",
};

/** Labels follow the labeling guide: OTHER stands alone. */
export function toggleLabel(current: Label[], label: Label): Label[] {
  if (label === "OTHER") return ["OTHER"];
  const withoutOther: Label[] = current.filter((l) => l !== "OTHER");
  const next = withoutOther.includes(label) ? withoutOther.filter((l) => l !== label) : [...withoutOther, label];
  return next.length ? LABELS.filter((l) => next.includes(l)) : ["OTHER"];
}

/** First sentence of a memory, used as a short title in lists. */
export function memoryTitle(text: string, max = 48): string {
  const first = text.split(/(?<=[.!?])\s/)[0] ?? text;
  return first.length > max ? `${first.slice(0, max - 1).trimEnd()}…` : first;
}

/** Greeting for the time of day on the user's device. */
export function greeting(date = new Date()): string {
  const hour = date.getHours();
  if (hour >= 5 && hour < 12) return "Günaydın";
  if (hour >= 12 && hour < 18) return "İyi günler";
  if (hour >= 18 && hour < 23) return "İyi akşamlar";
  return "İyi geceler";
}

/** Starters that help a caregiver begin writing a memory. */
export const PROMPTS = [
  "Çocukluğunda ",
  "Bayramlarda ",
  "En sevdiği yemek ",
  "İlk işinde ",
  "Bir yaz tatilinde ",
  "Evimizin bahçesinde ",
];
