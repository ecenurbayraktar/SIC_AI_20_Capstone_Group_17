import { Ionicons } from "@expo/vector-icons";
import { router } from "expo-router";
import React from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import type { Memory } from "../api/types";
import { APPROVAL, CATEGORY, memoryTitle } from "../lib/categories";
import { categoryTint, colors, radius, spacing, type } from "../theme";
import { Badge } from "./ui";

/** One memory in a list: category icon in place of a photo, title, labels and approval state. */
export function MemoryTile({ memory }: { memory: Memory }) {
  const label = memory.labels[0] ?? "OTHER";
  const main = CATEGORY[label];
  const tint = categoryTint[label];
  const approved = memory.approval_status === "approved";
  return (
      <Pressable
        accessibilityRole="button"
        onPress={() => router.push({ pathname: "/memory/[id]", params: { id: String(memory.id) } })}
        accessibilityLabel={`${memoryTitle(memory.memory_text)}, ${APPROVAL[memory.approval_status]}`}
        style={({ pressed }) => [styles.tile, pressed && { backgroundColor: colors.soft }]}
      >
        <View style={[styles.thumb, { backgroundColor: tint.bg }]}>
          <Ionicons name={main.icon} size={30} color={tint.fg} />
        </View>
        <View style={styles.body}>
          <Text style={styles.title} numberOfLines={2}>
            {memoryTitle(memory.memory_text, 60)}
          </Text>
          <Text style={styles.meta} numberOfLines={1}>
            {memory.labels.map((l) => CATEGORY[l].name).join(" · ")}
          </Text>
          <View style={styles.badges}>
            {approved ? (
              <Badge label={APPROVAL.approved} icon="shield-checkmark-outline" />
            ) : (
              <Badge label={APPROVAL[memory.approval_status]} tone="warning" icon="time-outline" />
            )}
            {memory.suggestion.needs_review && memory.label_source === "model" ? (
              <Badge label="Kategoriyi kontrol edin" tone="warning" />
            ) : null}
            {memory.sensitive ? <Badge label="Hassas" tone="warning" icon="eye-off-outline" /> : null}
          </View>
        </View>
        <Ionicons name="chevron-forward" size={24} color={colors.muted} />
      </Pressable>
  );
}

const styles = StyleSheet.create({
  tile: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.md,
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    borderWidth: 1,
    borderColor: colors.border,
    padding: spacing.md,
  },
  thumb: {
    width: 64,
    height: 64,
    borderRadius: radius.md,
    backgroundColor: colors.soft,
    alignItems: "center",
    justifyContent: "center",
  },
  body: { flex: 1, gap: 4 },
  title: { ...type.label, fontSize: 18, color: colors.ink },
  meta: { ...type.small, color: colors.muted },
  badges: { flexDirection: "row", flexWrap: "wrap", gap: 6, marginTop: 2 },
});
