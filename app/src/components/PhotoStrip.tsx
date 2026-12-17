import { Ionicons } from "@expo/vector-icons";
import React from "react";
import { ActivityIndicator, Image, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { colors, radius, spacing } from "../theme";

export interface StripPhoto {
  key: string;
  uri: string;
  label: string;
}

/**
 * The photos of one memory in a row, each with a remove button, and a large "add" tile at the end.
 * Used both before a memory is saved (local previews) and on a saved memory.
 */
export function PhotoStrip({
  photos,
  onAdd,
  onRemove,
  adding = false,
  max = 6,
}: {
  photos: StripPhoto[];
  onAdd: () => void;
  onRemove: (key: string) => void;
  adding?: boolean;
  max?: number;
}) {
  const full = photos.length >= max;
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.row}>
      {photos.map((photo) => (
        <View key={photo.key} style={styles.item}>
          <Image source={{ uri: photo.uri }} style={styles.image} resizeMode="cover" accessibilityLabel={photo.label} />
          <Pressable
            accessibilityRole="button"
            accessibilityLabel={`${photo.label} fotoğrafını kaldır`}
            onPress={() => onRemove(photo.key)}
            hitSlop={6}
            style={styles.remove}
          >
            <Ionicons name="close" size={20} color={colors.white} />
          </Pressable>
        </View>
      ))}
      {full ? null : (
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Fotoğraf ekle"
          onPress={onAdd}
          disabled={adding}
          style={({ pressed }) => [styles.item, styles.add, pressed && { backgroundColor: colors.accentSoft }]}
        >
          {adding ? (
            <ActivityIndicator color={colors.accent} />
          ) : (
            <>
              <Ionicons name="image-outline" size={30} color={colors.accent} />
              <Text style={styles.addText}>{photos.length ? "Ekle" : "Fotoğraf seç"}</Text>
            </>
          )}
        </Pressable>
      )}
    </ScrollView>
  );
}

const SIZE = 96;

const styles = StyleSheet.create({
  row: { gap: spacing.sm + 4, paddingVertical: 4, paddingRight: spacing.sm },
  item: { width: SIZE, height: SIZE, borderRadius: radius.md, overflow: "hidden", backgroundColor: colors.paperDeep },
  image: { width: "100%", height: "100%" },
  remove: {
    position: "absolute",
    top: 6,
    right: 6,
    width: 34,
    height: 34,
    borderRadius: 17,
    backgroundColor: "rgba(36,59,55,0.75)",
    alignItems: "center",
    justifyContent: "center",
  },
  add: {
    borderWidth: 2,
    borderStyle: "dashed",
    borderColor: colors.accent,
    backgroundColor: colors.surface,
    alignItems: "center",
    justifyContent: "center",
    gap: 6,
    padding: 8,
  },
  addText: { fontSize: 15, fontWeight: "700", color: colors.accent, textAlign: "center" },
});
