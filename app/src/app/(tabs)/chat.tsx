import { router, useLocalSearchParams } from "expo-router";
import React, { useCallback, useEffect, useRef, useState } from "react";
import { ScrollView, StyleSheet, Text } from "react-native";
import { api } from "../../api/client";
import type { Card, Label } from "../../api/types";
import { CardView } from "../../components/CardView";
import { Banner, Button, Chip, EmptyState, Header, Loading, Screen } from "../../components/ui";
import { cardStore } from "../../lib/cardStore";
import { CATEGORY, LABELS } from "../../lib/categories";
import { useProfiles } from "../../lib/ProfileContext";
import { colors, spacing, type } from "../../theme";

export default function ChatScreen() {
  const { active } = useProfiles();
  const params = useLocalSearchParams<{ memoryId?: string }>();
  const [category, setCategory] = useState<Label | undefined>(undefined);
  const [card, setCard] = useState<Card | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const draw = useCallback(
    async (body: { category?: Label; memory_ids?: number[] }) => {
      if (!active) return;
      setBusy(true);
      setError(null);
      try {
        setCard(await api.createCard(active.id, body));
      } catch (e) {
        setCard(null);
        setError(e instanceof Error ? e.message : String(e));
      } finally {
        setBusy(false);
      }
    },
    [active],
  );

  // Opened from a memory's page: draw a card from that memory once per visit.
  const handled = useRef<string | undefined>(undefined);
  useEffect(() => {
    if (!params.memoryId || !active || handled.current === params.memoryId) return;
    handled.current = params.memoryId;
    void draw({ memory_ids: [Number.parseInt(params.memoryId, 10)] });
  }, [params.memoryId, active, draw]);

  // A card belongs to one profile; hide it when the caregiver switches person.
  const shown = card && card.profile_id === active?.id ? card : null;

  if (!active) {
    return (
      <Screen>
        <Header title="Sohbet Kartı" />
        <EmptyState icon="person-add-outline" title="Profil yok" text="Sohbet kartı için önce Aile sekmesinden bir profil oluşturun." />
      </Screen>
    );
  }

  return (
    <Screen>
      <Header eyebrow={`${active.form_of_address} ile`} title="Sohbet Kartı" />
      <Text style={[type.body, { color: colors.muted, marginTop: -8 }]}>
        Onaylı bir anıdan küçük bir sohbet planı: önce siz anlatırsınız, sonra kolay bir soru sorarsınız. Hafıza sınanmaz.
      </Text>

      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips}>
        <Chip label="Herhangi biri" selected={!category} onPress={() => setCategory(undefined)} />
        {LABELS.map((label) => (
          <Chip key={label} label={CATEGORY[label].name} selected={category === label} onPress={() => setCategory(label)} />
        ))}
      </ScrollView>

      {error ? <Banner message={error} /> : null}
      {busy && !shown ? <Loading label="Kart hazırlanıyor…" /> : null}
      {shown ? <CardView card={shown} /> : null}

      {shown ? (
        <>
          <Button
            title="Birlikte Ekranında Aç"
            icon="heart-outline"
            variant="accent"
            large
            onPress={() => {
              cardStore.set(shown);
              router.push("/together");
            }}
          />
          <Button title="Başka Bir Kart" icon="refresh" variant="soft" busy={busy} onPress={() => draw({ category })} />
        </>
      ) : (
        <Button title="Sohbet Kartı Hazırla" icon="sparkles-outline" variant="accent" large busy={busy} onPress={() => draw({ category })} />
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({ chips: { gap: spacing.sm, paddingVertical: 2 } });
