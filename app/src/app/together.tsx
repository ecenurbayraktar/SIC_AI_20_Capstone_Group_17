import { Ionicons } from "@expo/vector-icons";
import { router } from "expo-router";
import React, { useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { api } from "../api/client";
import type { Card } from "../api/types";
import { Avatar } from "../components/ProfileRow";
import { Banner, Button, EmptyState, Screen } from "../components/ui";
import { cardStore } from "../lib/cardStore";
import { useProfiles } from "../lib/ProfileContext";
import { colors, radius, spacing, TOUCH } from "../theme";

/**
 * The screen the caregiver hands over or sits beside the person with: one thing at a time,
 * very large text, two big buttons. Choices are highlighted when tapped; none is "correct".
 */
export default function TogetherScreen() {
  const { active } = useProfiles();
  const [card, setCard] = useState<Card | null>(() => cardStore.take());
  const [started, setStarted] = useState(card !== null);
  const [picked, setPicked] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function next() {
    if (!active) return;
    setBusy(true);
    setError(null);
    setPicked(null);
    try {
      setCard(await api.createCard(active.id));
      setStarted(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  const close = () => (router.canGoBack() ? router.back() : router.replace("/"));

  return (
    <Screen edges={["top", "bottom"]}>
      <View style={styles.top}>
        <Pressable accessibilityRole="button" accessibilityLabel="Kapat" onPress={close} style={styles.close} hitSlop={8}>
          <Ionicons name="close" size={32} color={colors.ink} />
        </Pressable>
      </View>

      {!active ? (
        <EmptyState icon="person-add-outline" title="Profil yok" text="Önce bir profil oluşturun." />
      ) : (
        <>
          <View style={styles.hello}>
            <Text style={styles.helloText}>Merhaba{"\n"}{active.form_of_address}</Text>
            <Avatar name={active.form_of_address} size={96} />
          </View>

          <View style={styles.bubble}>
            {started && card ? (
              <>
                <Text style={styles.opener}>{card.opener}</Text>
                <Text style={styles.question}>{card.question}</Text>
                {card.choices.length ? (
                  <View style={styles.choices}>
                    {card.choices.map((choice) => (
                      <Pressable
                        key={choice}
                        accessibilityRole="button"
                        accessibilityState={{ selected: picked === choice }}
                        onPress={() => setPicked(choice)}
                        style={[styles.choice, picked === choice && styles.choicePicked]}
                      >
                        <Text style={[styles.choiceText, picked === choice && { color: colors.white }]}>{choice}</Text>
                      </Pressable>
                    ))}
                  </View>
                ) : null}
              </>
            ) : (
              <>
                <Ionicons name="chatbubble-ellipses-outline" size={64} color={colors.primary} />
                <Text style={styles.invite}>Bugün birlikte hatırlayalım mı?</Text>
              </>
            )}
          </View>

          {error ? <Banner message={error} /> : null}

          {started && card ? (
            <Button title="Başka Bir Soru" icon="refresh" large variant="soft" busy={busy} onPress={next} />
          ) : (
            <Button title="Sohbeti Başlat" icon="chatbubble-outline" large busy={busy} onPress={next} />
          )}
        </>
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  top: { flexDirection: "row", justifyContent: "flex-end" },
  close: { width: TOUCH, height: TOUCH, alignItems: "center", justifyContent: "center" },
  hello: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: spacing.md },
  helloText: { fontSize: 34, lineHeight: 42, fontWeight: "700", color: colors.ink, flex: 1 },
  bubble: {
    backgroundColor: colors.soft,
    borderRadius: 32,
    padding: spacing.xl,
    minHeight: 300,
    alignItems: "center",
    justifyContent: "center",
    gap: spacing.lg,
  },
  invite: { fontSize: 34, lineHeight: 44, fontWeight: "700", color: colors.ink, textAlign: "center" },
  opener: { fontSize: 28, lineHeight: 38, color: colors.ink, textAlign: "center" },
  question: { fontSize: 32, lineHeight: 42, fontWeight: "700", color: colors.primary, textAlign: "center" },
  choices: { width: "100%", gap: spacing.md },
  choice: {
    minHeight: 72,
    borderRadius: radius.lg,
    backgroundColor: colors.surface,
    borderWidth: 2,
    borderColor: colors.primary,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: spacing.md,
  },
  choicePicked: { backgroundColor: colors.primary },
  choiceText: { fontSize: 26, fontWeight: "700", color: colors.primary, textAlign: "center" },
});
