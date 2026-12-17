import { Ionicons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import React from "react";
import { Image, StyleSheet, Text, View, type StyleProp, type ViewStyle } from "react-native";
import { photoUri } from "../api/client";
import type { Memory, Photo } from "../api/types";
import { CATEGORY } from "../lib/categories";
import { categoryTint, colors, serif, shadow, spacing } from "../theme";
import { Tape } from "./ui";

/**
 * The picture of a memory: its first photo, or a painted stand-in in the category's colours
 * (soft sun, hills and the category icon) so an album page never looks empty.
 */
export function MemoryArt({
  memory,
  photo = memory.photos[0],
  iconSize = 44,
  style,
}: {
  memory: Memory;
  photo?: Photo;
  iconSize?: number;
  style?: StyleProp<ViewStyle>;
}) {
  if (photo) {
    return (
      <View style={[styles.frame, style]}>
        <Image
          source={{ uri: photoUri(photo) }}
          style={StyleSheet.absoluteFill}
          resizeMode="cover"
          accessibilityIgnoresInvertColors
          accessible
          accessibilityLabel={photo.caption ?? "Anının fotoğrafı"}
        />
      </View>
    );
  }
  const label = memory.labels[0] ?? "OTHER";
  const tint = categoryTint[label];
  return (
    <LinearGradient colors={tint.art} start={{ x: 0, y: 0 }} end={{ x: 0.4, y: 1 }} style={[styles.frame, style]}>
      <View style={[styles.sun, { width: iconSize * 1.6, height: iconSize * 1.6, borderRadius: iconSize }]} />
      <View style={[styles.hill, { left: "-20%", backgroundColor: "rgba(255,255,255,0.14)" }]} />
      <View style={[styles.hill, { right: "-30%", bottom: "-38%", backgroundColor: "rgba(0,0,0,0.08)" }]} />
      <View style={styles.center}>
        <Ionicons name={CATEGORY[label].icon} size={iconSize} color="rgba(255,255,255,0.92)" />
      </View>
    </LinearGradient>
  );
}

/**
 * A memory shown like an instant photo stuck into an album: white frame, tape on top,
 * a slight tilt and the text written below in serif.
 */
export function Polaroid({
  memory,
  tilt = -1.5,
  children,
  aspectRatio = 4 / 3,
  style,
}: {
  memory: Memory;
  tilt?: number;
  children?: React.ReactNode;
  aspectRatio?: number;
  style?: StyleProp<ViewStyle>;
}) {
  return (
    <View style={[styles.polaroid, { transform: [{ rotate: `${tilt}deg` }] }, style]}>
      <Tape />
      <MemoryArt memory={memory} iconSize={56} style={{ aspectRatio }} />
      {children ? <View style={styles.caption}>{children}</View> : null}
    </View>
  );
}

export function PolaroidText({ children, lines = 4 }: { children: string; lines?: number }) {
  return (
    <Text style={styles.text} numberOfLines={lines}>
      {children}
    </Text>
  );
}

const styles = StyleSheet.create({
  frame: { width: "100%", overflow: "hidden", borderRadius: 6, backgroundColor: colors.paperDeep },
  sun: { position: "absolute", top: "12%", right: "12%", backgroundColor: "rgba(255,246,230,0.35)" },
  hill: { position: "absolute", bottom: "-45%", width: "90%", height: "80%", borderRadius: 999 },
  center: { position: "absolute", top: 0, left: 0, right: 0, bottom: 0, alignItems: "center", justifyContent: "center" },
  polaroid: {
    backgroundColor: colors.surface,
    padding: 12,
    paddingBottom: spacing.md,
    borderRadius: 8,
    ...shadow,
  },
  caption: { paddingTop: spacing.md, paddingHorizontal: 4, gap: spacing.sm },
  text: { fontFamily: serif, fontSize: 21, lineHeight: 31, color: colors.ink },
});
