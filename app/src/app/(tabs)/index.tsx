import { Ionicons } from "@expo/vector-icons";
import { router } from "expo-router";
import React, { useMemo } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { api } from "../../api/client";
import { ActionTile } from "../../components/ActionTile";
import { ProfileRow } from "../../components/ProfileRow";
import { Banner, Button, EmptyState, Loading, Logo, Screen, SectionTitle } from "../../components/ui";
import { CATEGORY } from "../../lib/categories";
import { useProfiles } from "../../lib/ProfileContext";
import { useFocusData } from "../../lib/useFocusData";
import { colors, radius, spacing, type } from "../../theme";

/** Picks the same approved memory for the whole day, so the home screen does not change on every visit. */
function dayIndex(length: number): number {
  const today = new Date();
  const seed = today.getFullYear() * 400 + today.getMonth() * 31 + today.getDate();
  return seed % length;
}

export default function HomeScreen() {
  const { active, loading, error, refresh } = useProfiles();
  const memories = useFocusData(active ? () => api.listMemories(active.id) : null, active?.id ?? null);

  const approved = useMemo(
    () => (memories.data ?? []).filter((m) => m.approval_status === "approved" && !m.sensitive),
    [memories.data],
  );
  const pending = (memories.data ?? []).filter((m) => m.approval_status === "pending").length;
  const today = approved.length ? approved[dayIndex(approved.length)] : undefined;

  return (
    <Screen>
      <Logo />
      <View style={{ gap: 4 }}>
        <Text style={styles.greeting}>Merhaba!</Text>
        <Text style={styles.lead}>Aile anılarını ekleyin, onaylayın ve sevdiklerinizle birlikte hatırlayın.</Text>
      </View>

      {error ? <Banner message={error} onRetry={refresh} /> : null}
      {loading ? <Loading /> : null}

      {!loading && !error && !active ? (
        <EmptyState
          icon="person-add-outline"
          title="Önce bir profil oluşturun"
          text="Anılar ve sohbet kartları bir kişiye bağlıdır. Ona nasıl hitap ettiğinizi ve kaçınılacak konuları yazın."
          action={<Button title="Profil Oluştur" icon="add-circle-outline" onPress={() => router.push("/profile/edit")} />}
        />
      ) : null}

      {active ? (
        <>
          <ProfileRow profile={active} caption="Birlikte hatırladığınız kişi" onPress={() => router.navigate("/family")} />

          {pending > 0 ? (
            <Pressable accessibilityRole="button" onPress={() => router.navigate({ pathname: "/memories", params: { filter: "pending", at: String(Date.now()) } })}>
              <Banner tone="warning" message={`${pending} anı onayınızı bekliyor. Onaylanan anılar sohbet kartlarında kullanılır.`} />
            </Pressable>
          ) : null}

          <SectionTitle icon="calendar-outline" title="Günün Anısı" />
          {today ? (
            <Pressable
              accessibilityRole="button"
              onPress={() => router.push({ pathname: "/memory/[id]", params: { id: String(today.id) } })}
              style={({ pressed }) => [styles.today, pressed && { backgroundColor: colors.softPressed }]}
            >
              <View style={styles.todayIcon}>
                <Ionicons name={CATEGORY[today.labels[0] ?? "OTHER"].icon} size={36} color={colors.primary} />
              </View>
              <View style={{ flex: 1, gap: 4 }}>
                <Text style={styles.todayTitle}>{today.labels.map((l) => CATEGORY[l].name).join(" · ")}</Text>
                <Text style={styles.todayText} numberOfLines={4}>
                  {today.memory_text}
                </Text>
              </View>
              <Ionicons name="chevron-forward" size={24} color={colors.primary} />
            </Pressable>
          ) : memories.data ? (
            <Text style={styles.lead}>Onaylanmış bir anı olduğunda burada görünecek.</Text>
          ) : null}

          <View style={styles.grid}>
            <ActionTile icon="add-circle-outline" title="Anı Ekle" text="Yeni bir hatıra yazın" onPress={() => router.push("/memory/new")} />
            <ActionTile icon="images-outline" title="Anı Kütüphanesi" text="Anıları görün ve onaylayın" onPress={() => router.navigate("/memories")} />
            <ActionTile icon="chatbubble-ellipses-outline" title="Sohbet Kartı" text="Bir anıdan sohbet açın" onPress={() => router.navigate("/chat")} />
            <ActionTile icon="heart-outline" title="Birlikte" text="Büyük yazılı sohbet ekranı" onPress={() => router.push("/together")} />
          </View>
        </>
      ) : null}
    </Screen>
  );
}

const styles = StyleSheet.create({
  greeting: { ...type.display, color: colors.ink },
  lead: { ...type.body, color: colors.muted },
  today: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.md,
    backgroundColor: colors.soft,
    borderRadius: radius.lg,
    padding: spacing.md,
  },
  todayIcon: {
    width: 72,
    height: 72,
    borderRadius: radius.md,
    backgroundColor: colors.surface,
    alignItems: "center",
    justifyContent: "center",
  },
  todayTitle: { ...type.label, fontSize: 19, color: colors.ink },
  todayText: { ...type.body, color: colors.ink },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: spacing.md },
});
