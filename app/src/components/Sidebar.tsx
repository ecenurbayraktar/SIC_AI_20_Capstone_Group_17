import { Ionicons } from "@expo/vector-icons";
import { router } from "expo-router";
import type { BottomTabBarProps } from "expo-router/tabs";
import React, { type ComponentProps } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { useProfiles } from "../lib/ProfileContext";
import { colors, radius, shadowSoft, spacing, type } from "../theme";
import { Avatar } from "./ProfileRow";
import { Button, Logo } from "./ui";

type IconName = ComponentProps<typeof Ionicons>["name"];

/** Tab route name -> label and icons. Same order and words as the phone's bottom tabs. */
export const TABS: { name: string; title: string; icon: IconName; focusedIcon: IconName }[] = [
  { name: "index", title: "Bugün", icon: "sunny-outline", focusedIcon: "sunny" },
  { name: "memories", title: "Albüm", icon: "images-outline", focusedIcon: "images" },
  { name: "chat", title: "Sohbet", icon: "chatbubble-ellipses-outline", focusedIcon: "chatbubble-ellipses" },
  { name: "family", title: "Aile", icon: "people-outline", focusedIcon: "people" },
];

/**
 * Left-hand navigation for wide windows. It keeps the album look (paper, serif logo) and puts
 * the two most used actions, writing a memory and opening the person's screen, always in reach.
 */
export function Sidebar({ state, navigateToTab }: BottomTabBarProps) {
  const { active } = useProfiles();
  const current = state.routes[state.index]?.name;

  return (
    <View style={styles.bar} accessibilityRole="navigation">
      <View style={styles.logo}>
        <Logo />
      </View>

      {active ? (
        <Pressable
          accessibilityRole="button"
          accessibilityLabel={`Seçili kişi: ${active.form_of_address}. Değiştirmek için tıklayın.`}
          onPress={() => router.navigate("/family")}
          style={({ pressed, hovered }) => [
            styles.person,
            (pressed || hovered) && { backgroundColor: colors.paperDeep },
          ]}
        >
          <Avatar name={active.form_of_address} size={44} />
          <View style={{ flex: 1 }}>
            <Text style={styles.personCaption}>Kimin için</Text>
            <Text style={styles.personName} numberOfLines={1}>
              {active.form_of_address}
            </Text>
          </View>
          <Ionicons name="swap-horizontal" size={18} color={colors.muted} />
        </Pressable>
      ) : null}

      <View style={styles.items}>
        {TABS.map((tab) => {
          const route = state.routes.find((r) => r.name === tab.name);
          if (!route) return null;
          const focused = current === tab.name;
          return (
            <Pressable
              key={tab.name}
              accessibilityRole="link"
              accessibilityState={{ selected: focused }}
              accessibilityLabel={tab.title}
              onPress={() => navigateToTab(route.key)}
              style={({ hovered }) => [
                styles.item,
                focused ? styles.itemFocused : hovered ? { backgroundColor: colors.paperDeep } : null,
              ]}
            >
              <Ionicons
                name={focused ? tab.focusedIcon : tab.icon}
                size={24}
                color={focused ? colors.primaryDeep : colors.muted}
              />
              <Text style={[styles.itemText, { color: focused ? colors.primaryDeep : colors.ink }]}>{tab.title}</Text>
            </Pressable>
          );
        })}
      </View>

      <View style={{ flex: 1 }} />

      {active ? (
        <View style={styles.actions}>
          <Button title="Anı Yaz" icon="create-outline" variant="accent" onPress={() => router.push("/memory/new")} />
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Birlikte ekranını aç: büyük yazılı, sesli ekran"
            onPress={() => router.push("/together")}
            style={({ pressed, hovered }) => [
              styles.together,
              (pressed || hovered) && { backgroundColor: colors.primaryPressed },
            ]}
          >
            <Ionicons name="heart" size={22} color={colors.cream} />
            <View style={{ flex: 1 }}>
              <Text style={styles.togetherTitle}>Birlikte</Text>
              <Text style={styles.togetherText}>Kişinin ekranı</Text>
            </View>
            <Ionicons name="expand-outline" size={20} color={colors.cream} />
          </Pressable>
        </View>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  bar: {
    width: 272,
    backgroundColor: colors.surface,
    borderRightWidth: 1,
    borderRightColor: colors.border,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.lg,
    gap: spacing.md,
  },
  logo: { paddingHorizontal: spacing.sm, paddingBottom: spacing.sm },
  person: {
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
    padding: 10,
    borderRadius: radius.md,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.background,
  },
  personCaption: { ...type.small, fontSize: 13, color: colors.muted },
  personName: { ...type.label, color: colors.ink },
  items: { gap: 4, marginTop: spacing.sm },
  item: {
    flexDirection: "row",
    alignItems: "center",
    gap: 14,
    minHeight: 52,
    paddingHorizontal: 14,
    borderRadius: radius.md,
  },
  itemFocused: { backgroundColor: colors.soft },
  itemText: { ...type.label, fontSize: 18 },
  actions: { gap: spacing.sm },
  together: {
    flexDirection: "row",
    alignItems: "center",
    gap: 12,
    padding: 14,
    borderRadius: radius.md,
    backgroundColor: colors.primary,
    ...shadowSoft,
  },
  togetherTitle: { ...type.label, color: colors.cream },
  togetherText: { ...type.small, fontSize: 13, color: colors.cream, opacity: 0.85 },
});
