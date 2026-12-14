import type { Card } from "../api/types";

/** Hands the card shown on the caregiver's screen to the "Birlikte" screen without refetching it. */
let current: Card | null = null;

export const cardStore = {
  set(card: Card | null) {
    current = card;
  },
  take(): Card | null {
    const card = current;
    current = null;
    return card;
  },
};
