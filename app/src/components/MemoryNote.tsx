import { Ionicons } from "@expo/vector-icons";
import React from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import type { Memory } from "../api/types";
import { CATEGORY } from "../lib/categories";
import { categoryTint, colors, radius, serif, spacing, type } from "../theme";

/** A memory shown like a note card: an accent edge in its category colour and the text in a serif face. */
export function MemoryNote({ memory, caption, onPress }: { memory: Memory; caption: string; onPress?: () => void }) {
  const label = memory.labels[0] ?? "OTHER";
  const tint = categoryTint[label];
  return (
    <Pressable
      accessibilityRole={onPress ? "button" : "summary"}
      disabled={!onPress}
      onPress={onPress}
      style={({ pressed }) => [styles.note, { borderLeftColor: tint.fg }, pressed && { backgroundColor: colors.background }]}
    >
      <View style={styles.top}>
        <Text style={styles.caption}>{caption}</Text>
        <View style={[styles.tag, { backgroundColor: tint.bg }]}>
          <Ionicons name={CATEGORY[label].icon} size={16} color={tint.fg} />
          <Text style={[styles.tagText, { color: tint.fg }]}>{CATEGORY[label].name}</Text>
        </View>
      </View>
      <Text style={[styles.quoteMark, { color: tint.bg }]}>“</Text>
      <Text style={styles.text} numberOfLines={5}>
        {memory.memory_text}
      </Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  note: {
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    borderLeftWidth: 6,
    padding: spacing.lg,
    paddingTop: spacing.md,
    gap: 4,
    borderWidth: 1,
    borderColor: colors.border,
  },
  top: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: spacing.sm },
  caption: { ...type.small, fontWeight: "700", color: colors.muted, textTransform: "uppercase", letterSpacing: 0.8 },
  tag: { flexDirection: "row", alignItems: "center", gap: 4, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 4 },
  tagText: { fontSize: 14, fontWeight: "700" },
  quoteMark: { fontFamily: serif, fontSize: 72, lineHeight: 72, marginBottom: -36, marginTop: -4 },
  text: { fontFamily: serif, fontSize: 21, lineHeight: 32, color: colors.ink },
});
