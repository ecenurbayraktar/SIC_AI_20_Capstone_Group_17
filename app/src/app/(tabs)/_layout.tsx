import { Ionicons } from "@expo/vector-icons";
import { Tabs } from "expo-router/tabs";
import type { ComponentProps } from "react";
import { View, type ColorValue } from "react-native";
import { Sidebar } from "../../components/Sidebar";
import { useWide } from "../../lib/useLayout";
import { colors } from "../../theme";

type IconName = ComponentProps<typeof Ionicons>["name"];

/** The active tab sits in a soft pill, so it is clear where you are without reading the label. */
function icon(name: IconName, focusedName: IconName) {
  return function TabIcon({ color, focused }: { color: ColorValue | null; focused: boolean }) {
    return (
      <View
        style={{
          width: 60,
          height: 34,
          borderRadius: 17,
          alignItems: "center",
          justifyContent: "center",
          backgroundColor: focused ? colors.soft : "transparent",
        }}
      >
        <Ionicons
          name={focused ? focusedName : name}
          size={26}
          color={typeof color === "string" ? color : focused ? colors.primaryDeep : colors.muted}
        />
      </View>
    );
  };
}

export default function TabsLayout() {
  // Wide windows (desktop browser) get a sidebar on the left instead of the phone's bottom tabs.
  const wide = useWide();
  return (
    <Tabs
      tabBar={wide ? (props) => <Sidebar {...props} /> : undefined}
      screenOptions={{
        headerShown: false,
        tabBarPosition: wide ? "left" : "bottom",
        tabBarActiveTintColor: colors.primaryDeep,
        tabBarInactiveTintColor: colors.muted,
        tabBarLabelStyle: { fontSize: 14, fontWeight: "700", marginTop: 2 },
        tabBarStyle: {
          backgroundColor: colors.surface,
          borderTopColor: colors.border,
          minHeight: 72,
          paddingTop: 6,
        },
        sceneStyle: { backgroundColor: colors.background },
      }}
    >
      <Tabs.Screen name="index" options={{ title: "Bugün", tabBarIcon: icon("sunny-outline", "sunny") }} />
      <Tabs.Screen name="memories" options={{ title: "Albüm", tabBarIcon: icon("images-outline", "images") }} />
      <Tabs.Screen
        name="chat"
        options={{ title: "Sohbet", tabBarIcon: icon("chatbubble-ellipses-outline", "chatbubble-ellipses") }}
      />
      <Tabs.Screen name="family" options={{ title: "Aile", tabBarIcon: icon("people-outline", "people") }} />
    </Tabs>
  );
}
