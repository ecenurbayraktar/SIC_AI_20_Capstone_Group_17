import { router } from "expo-router";
import { LinearGradient } from "expo-linear-gradient";
import React, { useMemo } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { api } from "../../api/client";
import { ActionRow } from "../../components/ActionRow";
import { MemoryNote } from "../../components/MemoryNote";
import { Avatar } from "../../components/ProfileRow";
import { Banner, Button, EmptyState, Loading, Logo, Screen, Surface } from "../../components/ui";
import { greeting } from "../../lib/categories";
import { useProfiles } from "../../lib/ProfileContext";
import { useFocusData } from "../../lib/useFocusData";
import { categoryTint, colors, gradients, radius, spacing, type } from "../../theme";

/** Picks the same approved memory for the whole day, so the home screen does not change on every visit. */
function dayIndex(length: number): number {
  const today = new Date();
  const seed = today.getFullYear() * 400 + today.getMonth() * 31 + today.getDate();
  return seed % length;
}

function Stat({ value, label, onPress }: { value: number; label: string; onPress: () => void }) {
  return (
    <Pressable accessibilityRole="button" accessibilityLabel={`${value} ${label}`} onPress={onPress} style={styles.stat}>
      <Text style={styles.statValue}>{value}</Text>
      <Text style={styles.statLabel}>{label}</Text>
    </Pressable>
  );
}

export default function HomeScreen() {
  const { active, loading, error, refresh } = useProfiles();
  const memories = useFocusData(active ? () => api.listMemories(active.id) : null, active?.id ?? null);

  const list = useMemo(() => memories.data ?? [], [memories.data]);
  const usable = useMemo(() => list.filter((m) => m.approval_status === "approved" && !m.sensitive), [list]);
  const pending = list.filter((m) => m.approval_status === "pending").length;
  const today = usable.length ? usable[dayIndex(usable.length)] : undefined;
  const showPending = () => router.navigate({ pathname: "/memories", params: { filter: "pending", at: String(Date.now()) } });

  return (
    <Screen>
      <Logo />

      <LinearGradient colors={gradients.hero} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.hero}>
        <View style={[styles.bubble, { width: 160, height: 160, right: -40, top: -50 }]} />
        <View style={[styles.bubble, { width: 90, height: 90, right: 70, bottom: -40 }]} />
        <Text style={styles.heroTitle}>{greeting()}</Text>
        <Text style={styles.heroText}>
          {active ? `Bugün ${active.form_of_address} ile hangi anıyı paylaşacaksınız?` : "Sevdiklerinizin hatıralarını birlikte yaşatalım."}
        </Text>
        {active ? (
          <Pressable accessibilityRole="button" onPress={() => router.navigate("/family")} style={styles.person}>
            <Avatar name={active.form_of_address} size={40} />
            <Text style={styles.personText}>{active.form_of_address}</Text>
          </Pressable>
        ) : null}
      </LinearGradient>

      {error ? <Banner message={error} onRetry={refresh} /> : null}
      {loading ? <Loading /> : null}

      {!loading && !error && !active ? (
        <EmptyState
          icon="person-add-outline"
          title="Önce kimin için olduğunu yazın"
          text="Anılar ve sohbet kartları bir kişiye bağlıdır. Ona nasıl hitap ettiğinizi ve kaçınılacak konuları ekleyin."
          action={<Button title="Profil Oluştur" icon="add-circle-outline" onPress={() => router.push("/profile/edit")} />}
        />
      ) : null}

      {active ? (
        <>
          {memories.data ? (
            <View style={styles.stats}>
              <Stat value={usable.length} label="sohbete hazır" onPress={() => router.navigate("/memories")} />
              <Stat value={pending} label="onay bekliyor" onPress={showPending} />
              <Stat value={list.length} label="toplam anı" onPress={() => router.navigate("/memories")} />
            </View>
          ) : null}

          {today ? (
            <MemoryNote
              memory={today}
              caption="Bugünün hatırası"
              onPress={() => router.push({ pathname: "/memory/[id]", params: { id: String(today.id) } })}
            />
          ) : memories.data ? (
            <Banner tone="info" message="Bir anıyı onayladığınızda, her gün birini burada hatırlatacağız." />
          ) : null}

          <Surface style={styles.actions}>
            <ActionRow
              icon="create-outline"
              title="Yeni anı yaz"
              text="Kısa bir hatıra yeter"
              onPress={() => router.push("/memory/new")}
              tint={categoryTint.FOOD}
            />
            <ActionRow
              icon="book-outline"
              title="Anı defterini aç"
              text="Okuyun, düzeltin, onaylayın"
              onPress={() => router.navigate("/memories")}
              tint={categoryTint.CAREER}
            />
            <ActionRow
              icon="chatbubbles-outline"
              title="Sohbet kartı hazırla"
              text="Ne söyleyeceğinizi ve soracağınızı görün"
              onPress={() => router.navigate("/chat")}
              tint={categoryTint.FAMILY}
            />
            <ActionRow
              icon="sunny-outline"
              title="Birlikte zamanı"
              text="Büyük yazılı, sesli okunan ekran"
              onPress={() => router.push("/together")}
              tint={categoryTint.HOBBY}
            />
          </Surface>
        </>
      ) : null}
    </Screen>
  );
}

const styles = StyleSheet.create({
  hero: { borderRadius: radius.lg, padding: spacing.lg, gap: spacing.sm, overflow: "hidden" },
  bubble: { position: "absolute", borderRadius: 999, backgroundColor: "rgba(255,255,255,0.08)" },
  heroTitle: { ...type.display, color: colors.white },
  heroText: { ...type.body, color: "#E8F2EE" },
  person: {
    alignSelf: "flex-start",
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
    backgroundColor: "rgba(255,255,255,0.16)",
    borderRadius: 999,
    paddingVertical: 6,
    paddingLeft: 6,
    paddingRight: spacing.md,
    marginTop: spacing.xs,
  },
  personText: { ...type.label, color: colors.white },
  stats: { flexDirection: "row", gap: spacing.sm },
  stat: {
    flex: 1,
    backgroundColor: colors.surface,
    borderRadius: radius.md,
    borderWidth: 1,
    borderColor: colors.border,
    paddingVertical: 12,
    alignItems: "center",
  },
  statValue: { fontSize: 28, lineHeight: 34, fontWeight: "700", color: colors.primary },
  statLabel: { ...type.small, color: colors.muted, textAlign: "center" },
  actions: { padding: spacing.xs, gap: 0 },
});
