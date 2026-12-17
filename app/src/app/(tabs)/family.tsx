import { Ionicons } from "@expo/vector-icons";
import { router } from "expo-router";
import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { Avatar, ProfileRow } from "../../components/ProfileRow";
import { Banner, Button, EmptyState, Header, Loading, Screen, SectionTitle, Surface } from "../../components/ui";
import { useProfiles } from "../../lib/ProfileContext";
import { colors, spacing, type } from "../../theme";

function Terms({
  title,
  items,
  empty,
  avoid = false,
}: {
  title: string;
  items: string[];
  empty: string;
  avoid?: boolean;
}) {
  return (
    <View style={{ gap: 8 }}>
      <Text style={styles.termTitle}>{title}</Text>
      {items.length ? (
        <View style={styles.terms}>
          {items.map((item) => (
            <View key={item} style={[styles.term, avoid && styles.termAvoid]}>
              <Ionicons
                name={avoid ? "remove-circle-outline" : "heart-outline"}
                size={16}
                color={avoid ? colors.danger : colors.primaryDeep}
              />
              <Text style={[styles.termItem, avoid && { color: colors.danger }]}>{item}</Text>
            </View>
          ))}
        </View>
      ) : (
        <Text style={styles.termText}>{empty}</Text>
      )}
    </View>
  );
}

export default function FamilyScreen() {
  const { profiles, active, select, loading, error, refresh } = useProfiles();

  return (
    <Screen>
      <Header eyebrow="Kimin için?" title="Aile" />
      {error ? <Banner message={error} onRetry={refresh} /> : null}
      {loading ? <Loading /> : null}

      {active ? (
        <Surface style={{ gap: spacing.md + 4 }}>
          <View style={styles.hero}>
            <Avatar name={active.form_of_address} size={88} />
            <Text style={styles.heroName}>{active.form_of_address}</Text>
            <Text style={styles.heroMeta}>
              {active.display_name} · {active.memory_count} anı
            </Text>
          </View>
          <Terms title="Sevdiği şeyler" items={active.interests} empty="Henüz eklenmedi." />
          <Terms
            title="Kaçınılacak konular"
            items={active.excluded_topics}
            empty="Yok. Eklediğiniz konuları içeren anılar sohbet kartlarında kullanılmaz."
            avoid
          />
          <Button
            title="Profili Düzenle"
            icon="create-outline"
            variant="soft"
            onPress={() => router.push({ pathname: "/profile/edit", params: { id: String(active.id) } })}
          />
        </Surface>
      ) : null}

      {!loading && !error && profiles.length === 0 ? (
        <EmptyState
          icon="person-add-outline"
          title="Henüz profil yok"
          text="Birlikte hatırlayacağınız kişi için bir profil oluşturun."
        />
      ) : null}

      {profiles.length > 1 ? (
        <>
          <SectionTitle icon="people-outline" title="Kişi değiştir" />
          {profiles.map((profile) => (
            <ProfileRow key={profile.id} profile={profile} selected={profile.id === active?.id} onPress={() => select(profile.id)} />
          ))}
        </>
      ) : null}

      <Button title="Yeni Profil" icon="person-add-outline" onPress={() => router.push("/profile/edit")} />
    </Screen>
  );
}

const styles = StyleSheet.create({
  hero: { alignItems: "center", gap: 4, paddingTop: spacing.sm },
  heroName: { ...type.title, color: colors.ink, marginTop: spacing.sm },
  heroMeta: { ...type.body, color: colors.muted },
  termTitle: { ...type.label, color: colors.ink },
  termText: { ...type.body, color: colors.muted },
  terms: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  term: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 999,
    backgroundColor: colors.soft,
  },
  termAvoid: { backgroundColor: colors.dangerSoft },
  termItem: { fontSize: 16, fontWeight: "600", color: colors.primaryDeep },
});
