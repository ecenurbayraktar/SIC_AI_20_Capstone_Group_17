import { Ionicons } from "@expo/vector-icons";
import { router, useLocalSearchParams } from "expo-router";
import React, { useMemo, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { api } from "../../api/client";
import type { Label } from "../../api/types";
import { MemoryTile } from "../../components/MemoryTile";
import { Banner, Button, Chip, EmptyState, Header, Loading, Screen } from "../../components/ui";
import { CATEGORY, LABELS } from "../../lib/categories";
import { useProfiles } from "../../lib/ProfileContext";
import { useFocusData } from "../../lib/useFocusData";
import { colors, radius, spacing, TOUCH, type } from "../../theme";

type Filter = "all" | "pending" | Label;

const fold = (text: string) => text.toLocaleLowerCase("tr-TR");

export default function MemoriesScreen() {
  const { active } = useProfiles();
  const params = useLocalSearchParams<{ filter?: string; at?: string }>();
  const [filter, setFilter] = useState<Filter>(params.filter === "pending" ? "pending" : "all");
  // The home screen links here with filter=pending and a fresh `at`, so each tap applies the filter again.
  const [appliedAt, setAppliedAt] = useState(params.at);
  if (params.at !== appliedAt) {
    setAppliedAt(params.at);
    if (params.filter === "pending") setFilter("pending");
  }
  const [search, setSearch] = useState("");
  const memories = useFocusData(active ? () => api.listMemories(active.id) : null, active?.id ?? null);

  const shown = useMemo(() => {
    const needle = fold(search.trim());
    return (memories.data ?? [])
      .filter((m) =>
        filter === "all" ? true : filter === "pending" ? m.approval_status === "pending" : m.labels.includes(filter),
      )
      .filter((m) => !needle || fold(m.memory_text).includes(needle))
      .sort((a, b) => b.id - a.id);
  }, [memories.data, filter, search]);

  if (!active) {
    return (
      <Screen>
        <Header title="Albüm" />
        <EmptyState icon="person-add-outline" title="Profil yok" text="Anı eklemek için önce Aile sekmesinden bir profil oluşturun." />
      </Screen>
    );
  }

  return (
    <Screen>
      <Header
        eyebrow={`${active.form_of_address} için`}
        title="Anı Albümü"
        right={
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Yeni anı ekle"
            onPress={() => router.push("/memory/new")}
            style={({ pressed }) => [styles.add, pressed && { backgroundColor: colors.accentPressed }]}
          >
            <Ionicons name="add" size={32} color={colors.white} />
          </Pressable>
        }
      />
      {memories.data ? (
        <Text style={[type.body, { color: colors.muted, marginTop: -8 }]}>
          {memories.data.length} anı · {memories.data.reduce((n, m) => n + m.photos.length, 0)} fotoğraf ·{" "}
          {memories.data.filter((m) => m.approval_status === "pending").length} onay bekliyor
        </Text>
      ) : null}
      <View style={styles.search}>
        <Ionicons name="search" size={22} color={colors.muted} />
        <TextInput
          accessibilityLabel="Anılarda ara"
          placeholder="Anılarda ara…"
          placeholderTextColor={colors.muted}
          value={search}
          onChangeText={setSearch}
          style={styles.searchInput}
        />
      </View>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips}>
        <Chip label="Tümü" selected={filter === "all"} onPress={() => setFilter("all")} />
        <Chip label="Onay bekleyen" icon="time-outline" selected={filter === "pending"} onPress={() => setFilter("pending")} />
        {LABELS.map((label) => (
          <Chip key={label} label={CATEGORY[label].name} selected={filter === label} onPress={() => setFilter(label)} />
        ))}
      </ScrollView>


      {memories.error ? <Banner message={memories.error} onRetry={memories.reload} /> : null}
      {!memories.data && memories.loading ? <Loading /> : null}
      {memories.data && shown.length === 0 ? (
        <EmptyState
          icon="images-outline"
          title={memories.data.length ? "Bu filtrede anı yok" : "Henüz anı yok"}
          text={memories.data.length ? "Başka bir kategori seçin ya da aramayı temizleyin." : "Albümün ilk sayfası sizi bekliyor. Kısa bir hatıra ve bir fotoğrafla başlayın."}
          action={
            memories.data.length ? undefined : (
              <Button title="İlk Anıyı Ekle" icon="add" variant="accent" onPress={() => router.push("/memory/new")} />
            )
          }
        />
      ) : null}
      <View style={styles.grid}>
        {shown.map((memory, index) => (
          <MemoryTile key={memory.id} memory={memory} index={index} />
        ))}
      </View>
    </Screen>
  );
}

const styles = StyleSheet.create({
  search: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
    backgroundColor: colors.surface,
    borderWidth: 1.5,
    borderColor: colors.border,
    borderRadius: radius.pill,
    paddingHorizontal: spacing.md,
    minHeight: TOUCH,
  },
  searchInput: { ...type.body, flex: 1, color: colors.ink, paddingVertical: 10 },
  chips: { gap: spacing.sm, paddingVertical: 2 },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 14, paddingTop: spacing.xs },
  add: {
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: colors.accent,
    alignItems: "center",
    justifyContent: "center",
  },
});
