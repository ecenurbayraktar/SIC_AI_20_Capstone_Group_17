import { Ionicons } from "@expo/vector-icons";
import { router } from "expo-router";
import React from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import type { Memory } from "../api/types";
import { APPROVAL, CATEGORY, memoryTitle } from "../lib/categories";
import { categoryTint, colors, serif, shadowSoft, spacing } from "../theme";
import { useWide } from "../lib/useLayout";
import { MemoryArt } from "./MemoryArt";

/** One album page in the grid: the photo (or its painted stand-in), the first sentence and its state. */
export function MemoryTile({ memory, index = 0 }: { memory: Memory; index?: number }) {
  const label = memory.labels[0] ?? "OTHER";
  const approved = memory.approval_status === "approved";
  const check = memory.suggestion.needs_review && memory.label_source === "model";
  // Alternate a slight tilt, like photos placed by hand.
  const tilt = [-1, 0.8, 0.4, -0.6][index % 4];
  // Two photos per row on a phone, four on a desktop window.
  const wide = useWide();
  return (
    <Pressable
      accessibilityRole="button"
      onPress={() => router.push({ pathname: "/memory/[id]", params: { id: String(memory.id) } })}
      accessibilityLabel={`${memoryTitle(memory.memory_text, 80)}. ${APPROVAL[memory.approval_status]}${
        memory.photos.length ? `. ${memory.photos.length} fotoğraf` : ""
      }`}
      style={({ pressed, hovered }) => [
        styles.tile,
        wide && styles.tileWide,
        { transform: [{ rotate: `${hovered ? 0 : tilt}deg` }, { scale: pressed ? 0.98 : hovered ? 1.02 : 1 }] },
      ]}
    >
      <View>
        <MemoryArt memory={memory} iconSize={34} style={{ aspectRatio: 1 }} />
        {!approved ? (
          <View style={[styles.ribbon, { backgroundColor: colors.honey }]}>
            <Ionicons name="time-outline" size={15} color={colors.ink} />
            <Text style={styles.ribbonText}>Onay bekliyor</Text>
          </View>
        ) : null}
        {memory.photos.length > 1 ? (
          <View style={styles.photoCount}>
            <Ionicons name="images" size={14} color={colors.white} />
            <Text style={styles.photoCountText}>{memory.photos.length}</Text>
          </View>
        ) : null}
      </View>
      <Text style={styles.title} numberOfLines={3}>
        {memoryTitle(memory.memory_text, 70)}
      </Text>
      <View style={styles.meta}>
        <View style={[styles.dot, { backgroundColor: categoryTint[label].fg }]} />
        <Text style={styles.metaText} numberOfLines={1}>
          {memory.labels.map((l) => CATEGORY[l].name).join(" · ")}
        </Text>
        {memory.sensitive ? <Ionicons name="eye-off-outline" size={16} color={colors.warning} /> : null}
        {check ? <Ionicons name="help-circle" size={18} color={colors.warning} accessibilityLabel="Kategoriyi kontrol edin" /> : null}
      </View>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  tile: {
    flexBasis: "46%",
    flexGrow: 1,
    maxWidth: "50%",
    backgroundColor: colors.surface,
    borderRadius: 8,
    padding: 8,
    paddingBottom: 12,
    gap: spacing.sm,
    ...shadowSoft,
  },
  tileWide: { flexBasis: "22%", maxWidth: "25%" },
  ribbon: {
    position: "absolute",
    left: 6,
    top: 6,
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 999,
  },
  ribbonText: { fontSize: 13, fontWeight: "700", color: colors.ink },
  photoCount: {
    position: "absolute",
    right: 6,
    bottom: 6,
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 999,
    backgroundColor: "rgba(0,0,0,0.5)",
  },
  photoCountText: { fontSize: 13, fontWeight: "700", color: colors.white },
  title: { fontFamily: serif, fontSize: 17, lineHeight: 23, color: colors.ink, paddingHorizontal: 2 },
  meta: { flexDirection: "row", alignItems: "center", gap: 6, paddingHorizontal: 2 },
  dot: { width: 9, height: 9, borderRadius: 5 },
  metaText: { fontSize: 14, color: colors.muted, flex: 1, fontWeight: "600" },
});
