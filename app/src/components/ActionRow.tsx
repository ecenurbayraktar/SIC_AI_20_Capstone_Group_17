import { Ionicons } from "@expo/vector-icons";
import React, { type ComponentProps } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { colors, radius, spacing, type } from "../theme";

type IconName = ComponentProps<typeof Ionicons>["name"];

/** A wide shortcut row: tinted icon, a verb-first title and one line saying what happens. */
export function ActionRow({
  icon,
  title,
  text,
  onPress,
  tint = { fg: colors.primary, bg: colors.soft },
}: {
  icon: IconName;
  title: string;
  text: string;
  onPress: () => void;
  tint?: { fg: string; bg: string };
}) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={`${title}. ${text}`}
      onPress={onPress}
      style={({ pressed }) => [styles.row, pressed && { backgroundColor: colors.background }]}
    >
      <View style={[styles.icon, { backgroundColor: tint.bg }]}>
        <Ionicons name={icon} size={26} color={tint.fg} />
      </View>
      <View style={{ flex: 1 }}>
        <Text style={styles.title}>{title}</Text>
        <Text style={styles.text}>{text}</Text>
      </View>
      <Ionicons name="chevron-forward" size={22} color={colors.muted} />
    </Pressable>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.md,
    paddingVertical: 14,
    paddingHorizontal: spacing.md,
    borderRadius: radius.md,
  },
  icon: { width: 52, height: 52, borderRadius: 16, alignItems: "center", justifyContent: "center" },
  title: { ...type.label, fontSize: 18, color: colors.ink },
  text: { ...type.small, color: colors.muted },
});
