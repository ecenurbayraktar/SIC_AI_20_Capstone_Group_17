import { Ionicons } from "@expo/vector-icons";
import { Tabs } from "expo-router/tabs";
import type { ComponentProps } from "react";
import type { ColorValue } from "react-native";
import { colors } from "../../theme";

type IconName = ComponentProps<typeof Ionicons>["name"];

function icon(name: IconName, focusedName: IconName) {
  return function TabIcon({ color, focused }: { color: ColorValue | null; focused: boolean }) {
    return (
      <Ionicons
        name={focused ? focusedName : name}
        size={28}
        color={typeof color === "string" ? color : focused ? colors.primary : colors.muted}
      />
    );
  };
}

export default function TabsLayout() {
  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        tabBarActiveTintColor: colors.primary,
        tabBarInactiveTintColor: colors.muted,
        tabBarLabelStyle: { fontSize: 14, fontWeight: "600" },
        tabBarStyle: { backgroundColor: colors.surface, borderTopColor: colors.border, minHeight: 64 },
        sceneStyle: { backgroundColor: colors.background },
      }}
    >
      <Tabs.Screen name="index" options={{ title: "Ana Sayfa", tabBarIcon: icon("home-outline", "home") }} />
      <Tabs.Screen name="memories" options={{ title: "Anılar", tabBarIcon: icon("images-outline", "images") }} />
      <Tabs.Screen
        name="chat"
        options={{ title: "Sohbet", tabBarIcon: icon("chatbubble-ellipses-outline", "chatbubble-ellipses") }}
      />
      <Tabs.Screen name="family" options={{ title: "Aile", tabBarIcon: icon("person-outline", "person") }} />
    </Tabs>
  );
}
