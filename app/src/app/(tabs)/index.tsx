import { Ionicons } from "@expo/vector-icons";
import { router } from "expo-router";
import React, { useMemo, useState, type ComponentProps } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { api } from "../../api/client";
import type { Memory } from "../../api/types";
import { Polaroid, PolaroidText } from "../../components/MemoryArt";
import { Avatar } from "../../components/ProfileRow";
import { Banner, Button, Columns, EmptyState, Eyebrow, Loading, Logo, Screen, SectionTitle } from "../../components/ui";
import { cardStore } from "../../lib/cardStore";
import { CATEGORY, greeting, todayLine, upper } from "../../lib/categories";
import { useProfiles } from "../../lib/ProfileContext";
import { useWide } from "../../lib/useLayout";
import { useFocusData } from "../../lib/useFocusData";
import { categoryTint, colors, radius, serif, shadowSoft, spacing, type } from "../../theme";

type IconName = ComponentProps<typeof Ionicons>["name"];

/** Picks the same memory for the whole day, preferring ones with a photo. */
function memoryOfTheDay(usable: Memory[]): Memory | undefined {
  const withPhoto = usable.filter((m) => m.photos.length);
  const pool = withPhoto.length ? withPhoto : usable;
  if (!pool.length) return undefined;
  const today = new Date();
  const seed = today.getFullYear() * 400 + today.getMonth() * 31 + today.getDate();
  return pool[seed % pool.length];
}

/** A big square shortcut on the home page: coloured paper, an icon in a circle and a verb-first title. */
function Tile({
  icon,
  title,
  text,
  tint,
  onPress,
}: {
  icon: IconName;
  title: string;
  text: string;
  tint: { fg: string; bg: string };
  onPress: () => void;
}) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={`${title}. ${text}`}
      onPress={onPress}
      style={({ pressed }) => [styles.tile, { backgroundColor: tint.bg }, pressed && { transform: [{ scale: 0.98 }] }]}
    >
      <View style={styles.tileIcon}>
        <Ionicons name={icon} size={30} color={tint.fg} />
      </View>
      <Text style={[styles.tileTitle, { color: tint.fg }]}>{title}</Text>
      <Text style={styles.tileText}>{text}</Text>
    </Pressable>
  );
}

function Count({
  value,
  label,
  highlight,
  onPress,
}: {
  value: number;
  label: string;
  highlight?: boolean;
  onPress: () => void;
}) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={`${value} ${label}`}
      onPress={onPress}
      style={[styles.count, highlight && { backgroundColor: colors.honeySoft }]}
    >
      <Text style={[styles.countValue, highlight && { color: colors.warning }]}>{value}</Text>
      <Text style={styles.countLabel}>{label}</Text>
    </Pressable>
  );
}

export default function HomeScreen() {
  const { active, loading, error, refresh } = useProfiles();
  const memories = useFocusData(active ? () => api.listMemories(active.id) : null, active?.id ?? null);
  const wide = useWide();
  const [opening, setOpening] = useState(false);
  const [cardError, setCardError] = useState<string | null>(null);

  const list = useMemo(() => memories.data ?? [], [memories.data]);
  const usable = useMemo(() => list.filter((m) => m.approval_status === "approved" && !m.sensitive), [list]);
  const pending = list.filter((m) => m.approval_status === "pending").length;
  const today = memoryOfTheDay(usable);
  const showPending = () =>
    router.navigate({ pathname: "/memories", params: { filter: "pending", at: String(Date.now()) } });

  /** One tap from the album page to the person's screen, with a card drawn from today's memory. */
  async function openTogether(memory: Memory) {
    if (!active) return;
    setOpening(true);
    setCardError(null);
    try {
      cardStore.set(await api.createCard(active.id, { memory_ids: [memory.id] }));
      router.push("/together");
    } catch (e) {
      setCardError(e instanceof Error ? e.message : String(e));
    } finally {
      setOpening(false);
    }
  }

  return (
    <Screen width="wide">
      {/* On a desktop window the sidebar already shows the logo and the selected person. */}
      {wide ? null : (
        <View style={styles.top}>
          <Logo />
          {active ? (
            <Pressable
              accessibilityRole="button"
              accessibilityLabel={`Seçili kişi: ${active.form_of_address}. Değiştirmek için dokunun.`}
              onPress={() => router.navigate("/family")}
              style={styles.person}
            >
              <Avatar name={active.form_of_address} size={40} />
              <Ionicons name="chevron-down" size={18} color={colors.muted} />
            </Pressable>
          ) : null}
        </View>
      )}

      <View style={{ gap: 6, marginTop: spacing.sm }}>
        <Eyebrow>{todayLine()}</Eyebrow>
        <Text accessibilityRole="header" style={styles.hello}>
          {greeting()}
          {active ? "," : ""}
        </Text>
        <Text style={styles.lead}>
          {active
            ? `Bugün ${active.form_of_address} ile hangi anıyı paylaşacaksınız?`
            : "Sevdiklerinizin hatıralarını birlikte yaşatalım."}
        </Text>
      </View>

      {error ? <Banner message={error} onRetry={refresh} /> : null}
      {loading ? <Loading /> : null}

      {!loading && !error && !active ? (
        <EmptyState
          icon="person-add-outline"
          title="Önce kimin için olduğunu yazın"
          text="Anılar ve sohbet kartları bir kişiye bağlıdır. Ona nasıl hitap ettiğinizi ve kaçınılacak konuları ekleyin."
          action={
            <Button title="Profil Oluştur" icon="add-circle-outline" onPress={() => router.push("/profile/edit")} />
          }
        />
      ) : null}

      {active ? (
        <Columns weights={[1.15, 1]}>
          {today ? (
            <View style={styles.todayBlock}>
              <View style={styles.todayLabel}>
                <Ionicons name="sunny" size={18} color={colors.accent} />
                <Text style={styles.todayLabelText}>{upper("Bugünün hatırası")}</Text>
              </View>
              <Pressable
                accessibilityRole="button"
                accessibilityLabel={`Bugünün hatırası: ${today.memory_text}`}
                onPress={() => router.push({ pathname: "/memory/[id]", params: { id: String(today.id) } })}
              >
                <Polaroid memory={today} tilt={-1.2}>
                  <PolaroidText lines={4}>{today.memory_text}</PolaroidText>
                  <View style={styles.tags}>
                    {today.labels.map((l) => (
                      <View key={l} style={[styles.tag, { backgroundColor: categoryTint[l].bg }]}>
                        <Ionicons name={CATEGORY[l].icon} size={15} color={categoryTint[l].fg} />
                        <Text style={[styles.tagText, { color: categoryTint[l].fg }]}>{CATEGORY[l].name}</Text>
                      </View>
                    ))}
                    {today.photos.length ? null : <Text style={styles.noPhoto}>Fotoğraf eklenebilir</Text>}
                  </View>
                </Polaroid>
              </Pressable>
              {cardError ? <Banner message={cardError} /> : null}
              <Button
                title="Bu Anıyla Birlikte Bakın"
                icon="heart-outline"
                variant="accent"
                large
                busy={opening}
                onPress={() => void openTogether(today)}
              />
            </View>
          ) : memories.data ? (
            <Banner
              tone="info"
              message="Bir anıyı onayladığınızda, her gün birini burada albüm sayfası gibi göstereceğiz."
            />
          ) : null}

          <>
            {memories.data ? (
              <View style={styles.counts}>
                <Count value={list.length} label="anı" onPress={() => router.navigate("/memories")} />
                <View style={styles.countRule} />
                <Count value={usable.length} label="sohbete hazır" onPress={() => router.navigate("/memories")} />
                <View style={styles.countRule} />
                <Count value={pending} label="onay bekliyor" highlight={pending > 0} onPress={showPending} />
              </View>
            ) : null}

            <SectionTitle title="Ne yapmak istersiniz?" />
            <View style={styles.grid}>
              <Tile
                icon="create-outline"
                title="Anı Yaz"
                text="Kısa bir hatıra ve bir fotoğraf"
                tint={{ fg: categoryTint.FOOD.fg, bg: colors.accentSoft }}
                onPress={() => router.push("/memory/new")}
              />
              <Tile
                icon="images-outline"
                title="Albüm"
                text="Okuyun, düzeltin, onaylayın"
                tint={{ fg: categoryTint.FAMILY.fg, bg: colors.soft }}
                onPress={() => router.navigate("/memories")}
              />
              <Tile
                icon="chatbubbles-outline"
                title="Sohbet Kartı"
                text="Ne söyleyip ne soracağınız"
                tint={{ fg: categoryTint.CAREER.fg, bg: categoryTint.CAREER.bg }}
                onPress={() => router.navigate("/chat")}
              />
              <Tile
                icon="heart-outline"
                title="Birlikte"
                text="Büyük yazılı, sesli ekran"
                tint={{ fg: colors.warning, bg: colors.honeySoft }}
                onPress={() => router.push("/together")}
              />
            </View>
          </>
        </Columns>
      ) : null}
    </Screen>
  );
}

const styles = StyleSheet.create({
  top: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", minHeight: 52 },
  person: {
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
    paddingLeft: 4,
    paddingRight: 10,
    paddingVertical: 4,
    borderRadius: radius.pill,
    backgroundColor: colors.surface,
    borderWidth: 1,
    borderColor: colors.border,
  },
  hello: { ...type.display, fontSize: 38, lineHeight: 46, color: colors.ink },
  lead: { ...type.body, fontSize: 19, color: colors.muted },
  todayBlock: { gap: spacing.md, marginTop: spacing.sm },
  todayLabel: { flexDirection: "row", alignItems: "center", gap: 6, alignSelf: "center" },
  todayLabelText: { ...type.eyebrow, color: colors.accent },
  tags: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", gap: 6 },
  tag: {
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
    borderRadius: 999,
    paddingHorizontal: 10,
    paddingVertical: 4,
  },
  tagText: { fontSize: 14, fontWeight: "700" },
  noPhoto: { ...type.small, color: colors.muted, fontStyle: "italic", marginLeft: 4 },
  counts: {
    flexDirection: "row",
    alignItems: "stretch",
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    borderWidth: 1,
    borderColor: colors.border,
    padding: 6,
    ...shadowSoft,
  },
  count: { flex: 1, alignItems: "center", paddingVertical: 8, borderRadius: radius.md },
  countRule: { width: 1, backgroundColor: colors.border, marginVertical: 10 },
  countValue: { fontFamily: serif, fontSize: 28, lineHeight: 34, fontWeight: "700", color: colors.primary },
  countLabel: { ...type.small, color: colors.muted, textAlign: "center" },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 12 },
  tile: {
    flexBasis: "47%",
    flexGrow: 1,
    minHeight: 150,
    borderRadius: radius.lg,
    padding: spacing.md,
    gap: 6,
  },
  tileIcon: {
    width: 52,
    height: 52,
    borderRadius: 26,
    backgroundColor: "rgba(255,255,255,0.75)",
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 4,
  },
  tileTitle: { fontFamily: serif, fontSize: 21, lineHeight: 27, fontWeight: "700" },
  tileText: { ...type.small, color: colors.ink },
});
