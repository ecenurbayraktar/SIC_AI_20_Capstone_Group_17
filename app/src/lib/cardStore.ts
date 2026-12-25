import type { Card } from "../api/types";

/** Hands the card shown on the caregiver's screen to the "Birlikte" screen without refetching it. */
let current: Card | null = null;

export const cardStore = {
  set(card: Card | null) {
    current = card;
  },
  /** Reads the card without removing it, so it is safe while rendering. */
  peek(): Card | null {
    return current;
  },
  /** Call once the card is on screen, so the next plain visit starts with the welcome. */
  clear() {
    current = null;
  },
};
