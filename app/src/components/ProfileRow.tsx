import { Ionicons } from "@expo/vector-icons";
import React from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import type { Profile } from "../api/types";
import { colors, radius, serif, spacing, type } from "../theme";

export function initials(name: string): string {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]!.toLocaleUpperCase("tr-TR"))
    .join("");
}

export function Avatar({ name, size = 56 }: { name: string; size?: number }) {
  return (
    <View style={[styles.avatar, { width: size, height: size, borderRadius: size / 2 }]}>
      <Text style={[styles.avatarText, { fontSize: size * 0.38 }]}>{initials(name)}</Text>
    </View>
  );
}

/** The person the caregiver is working for; tapping it opens the family tab. */
export function ProfileRow({
  profile,
  onPress,
  selected = false,
  caption,
}: {
  profile: Profile;
  onPress?: () => void;
  selected?: boolean;
  caption?: string;
}) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ selected }}
      disabled={!onPress}
      onPress={onPress}
      style={({ pressed }) => [styles.row, selected && styles.selected, pressed && { backgroundColor: colors.soft }]}
    >
      <Avatar name={profile.form_of_address || profile.display_name} />
      <View style={{ flex: 1 }}>
        {caption ? <Text style={styles.caption}>{caption}</Text> : null}
        <Text style={styles.name}>{profile.form_of_address}</Text>
        <Text style={styles.meta}>
          {profile.display_name} · {profile.memory_count} anı
        </Text>
      </View>
      {selected ? (
        <Ionicons name="checkmark-circle" size={28} color={colors.primary} />
      ) : onPress ? (
        <Ionicons name="chevron-forward" size={24} color={colors.muted} />
      ) : null}
    </Pressable>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.md,
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    borderWidth: 1,
    borderColor: colors.border,
    padding: spacing.md,
  },
  selected: { borderColor: colors.primary, borderWidth: 2 },
  avatar: { backgroundColor: colors.accentSoft, alignItems: "center", justifyContent: "center" },
  avatarText: { color: "#9E4F2A", fontWeight: "700", fontFamily: serif },
  caption: { ...type.small, color: colors.muted },
  name: { ...type.heading, color: colors.ink },
  meta: { ...type.small, color: colors.muted },
});
