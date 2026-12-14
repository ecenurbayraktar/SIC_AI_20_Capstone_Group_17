import { router } from "expo-router";
import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { ProfileRow } from "../../components/ProfileRow";
import { Banner, Button, EmptyState, Header, Loading, Screen, SectionTitle, Surface } from "../../components/ui";
import { useProfiles } from "../../lib/ProfileContext";
import { colors, spacing, type } from "../../theme";

function Terms({ title, items, empty }: { title: string; items: string[]; empty: string }) {
  return (
    <View style={{ gap: 4 }}>
      <Text style={styles.termTitle}>{title}</Text>
      <Text style={styles.termText}>{items.length ? items.join(", ") : empty}</Text>
    </View>
  );
}

export default function FamilyScreen() {
  const { profiles, active, select, loading, error, refresh } = useProfiles();

  return (
    <Screen>
      <Header title="Aile" />
      {error ? <Banner message={error} onRetry={refresh} /> : null}
      {loading ? <Loading /> : null}

      {active ? (
        <Surface style={{ gap: spacing.md }}>
          <ProfileRow profile={active} caption="Seçili kişi" />
          <Terms title="İlgi alanları" items={active.interests} empty="Henüz eklenmedi." />
          <Terms title="Kaçınılacak konular" items={active.excluded_topics} empty="Yok. Bu konuları içeren anılar sohbet kartlarında kullanılmaz." />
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
  termTitle: { ...type.label, color: colors.ink },
  termText: { ...type.body, color: colors.muted },
});
