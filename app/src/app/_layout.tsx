import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import { SafeAreaProvider } from "react-native-safe-area-context";
import { ProfileProvider } from "../lib/ProfileContext";
import { colors } from "../theme";

export default function RootLayout() {
  return (
    <SafeAreaProvider>
      <ProfileProvider>
        <StatusBar style="dark" />
        <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: colors.background } }}>
          <Stack.Screen name="(tabs)" />
          <Stack.Screen name="memory/new" options={{ presentation: "modal" }} />
          <Stack.Screen name="memory/[id]" />
          <Stack.Screen name="profile/edit" options={{ presentation: "modal" }} />
          <Stack.Screen name="together" options={{ presentation: "fullScreenModal", animation: "fade" }} />
        </Stack>
      </ProfileProvider>
    </SafeAreaProvider>
  );
}
