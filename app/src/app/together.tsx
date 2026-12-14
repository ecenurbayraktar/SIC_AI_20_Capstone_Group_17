import { Ionicons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import { router } from "expo-router";
import * as Speech from "expo-speech";
import React, { useEffect, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { api } from "../api/client";
import type { Card } from "../api/types";
import { Banner, Button, EmptyState } from "../components/ui";
import { cardStore } from "../lib/cardStore";
import { useProfiles } from "../lib/ProfileContext";
import { colors, gradients, radius, serif, spacing, TOUCH } from "../theme";

const SIZES = [1, 1.15, 1.3];

/**
 * The view to use with the person: one card at a time, very large serif text,
 * optional read-aloud and a larger text size. Choices light up when tapped; none is "correct".
 */
export default function TogetherScreen() {
  const { active } = useProfiles();
  const [card, setCard] = useState<Card | null>(() => cardStore.take());
  const [picked, setPicked] = useState<string | null>(null);
  const [size, setSize] = useState(0);
  const [speaking, setSpeaking] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const scale = SIZES[size]!;

  useEffect(() => () => void Speech.stop(), []);

  async function next() {
    if (!active) return;
    void Speech.stop();
    setSpeaking(false);
    setBusy(true);
    setError(null);
    setPicked(null);
    try {
      setCard(await api.createCard(active.id));
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  function readAloud() {
    if (speaking) {
      void Speech.stop();
      setSpeaking(false);
      return;
    }
    const text = card ? `${card.opener} ${card.question}` : `${active?.form_of_address ?? ""}, biraz sohbet edelim mi?`;
    setSpeaking(true);
    Speech.speak(text, {
      language: "tr-TR",
      rate: 0.85,
      onDone: () => setSpeaking(false),
      onStopped: () => setSpeaking(false),
      onError: () => setSpeaking(false),
    });
  }

  const close = () => {
    void Speech.stop();
    if (router.canGoBack()) router.back();
    else router.replace("/");
  };

  return (
    <LinearGradient colors={gradients.calm} style={{ flex: 1 }}>
      <SafeAreaView style={{ flex: 1 }} edges={["top", "bottom"]}>
        <View style={styles.toolbar}>
          <Pressable accessibilityRole="button" accessibilityLabel="Kapat" onPress={close} style={styles.tool} hitSlop={8}>
            <Ionicons name="close" size={30} color={colors.ink} />
          </Pressable>
          <View style={{ flex: 1 }} />
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Yazıyı büyüt"
            onPress={() => setSize((s) => (s + 1) % SIZES.length)}
            style={styles.tool}
          >
            <Text style={styles.toolText}>
              A<Text style={{ fontSize: 26 }}>A</Text>
            </Text>
          </Pressable>
          <Pressable
            accessibilityRole="button"
            accessibilityLabel={speaking ? "Okumayı durdur" : "Sesli oku"}
            onPress={readAloud}
            style={[styles.tool, speaking && { backgroundColor: colors.primary }]}
          >
            <Ionicons name={speaking ? "stop" : "volume-high-outline"} size={26} color={speaking ? colors.white : colors.ink} />
          </Pressable>
        </View>

        <ScrollView contentContainerStyle={styles.body}>
          <View style={styles.column}>
            {!active ? (
              <EmptyState icon="person-add-outline" title="Profil yok" text="Önce bir profil oluşturun." />
            ) : card ? (
              <>
                <View style={styles.speech}>
                  <Text style={[styles.opener, { fontSize: 26 * scale, lineHeight: 38 * scale }]}>{card.opener}</Text>
                  <View style={styles.speechTail} />
                </View>
                <Text style={[styles.question, { fontSize: 32 * scale, lineHeight: 44 * scale }]}>{card.question}</Text>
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
                        {picked === choice ? <Ionicons name="heart" size={28 * scale} color={colors.white} /> : null}
                        <Text style={[styles.choiceText, { fontSize: 26 * scale }, picked === choice && { color: colors.white }]}>
                          {choice}
                        </Text>
                      </Pressable>
                    ))}
                  </View>
                ) : null}
              </>
            ) : (
              <View style={styles.welcome}>
                <View style={styles.sun}>
                  <Ionicons name="sunny" size={56} color={colors.white} />
                </View>
                <Text style={[styles.welcomeText, { fontSize: 36 * scale, lineHeight: 48 * scale }]}>
                  {active.form_of_address},{"\n"}biraz sohbet edelim mi?
                </Text>
              </View>
            )}

            {error ? <Banner message={error} /> : null}
          </View>
        </ScrollView>

        {active ? (
          <View style={styles.footer}>
            <Button
              title={card ? "Başka Bir Anı" : "Başlayalım"}
              icon={card ? "refresh" : "chatbubbles-outline"}
              large
              variant={card ? "soft" : "primary"}
              busy={busy}
              onPress={next}
            />
          </View>
        ) : null}
      </SafeAreaView>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  toolbar: { flexDirection: "row", alignItems: "center", gap: spacing.sm, paddingHorizontal: spacing.md, paddingTop: spacing.sm },
  tool: {
    width: TOUCH,
    height: TOUCH,
    borderRadius: TOUCH / 2,
    backgroundColor: colors.surface,
    alignItems: "center",
    justifyContent: "center",
    borderWidth: 1,
    borderColor: colors.border,
  },
  toolText: { fontSize: 18, fontWeight: "700", color: colors.ink },
  body: { flexGrow: 1, justifyContent: "center", padding: spacing.lg, alignItems: "center" },
  column: { width: "100%", maxWidth: 640, gap: spacing.lg },
  speech: { backgroundColor: colors.surface, borderRadius: 28, borderBottomLeftRadius: 8, padding: spacing.lg },
  speechTail: {
    position: "absolute",
    left: 0,
    bottom: -14,
    width: 0,
    height: 0,
    borderTopWidth: 16,
    borderRightWidth: 22,
    borderTopColor: colors.surface,
    borderRightColor: "transparent",
  },
  opener: { fontFamily: serif, color: colors.ink },
  question: { fontFamily: serif, fontWeight: "700", color: colors.primary, textAlign: "center", marginTop: spacing.sm },
  choices: { gap: spacing.md },
  choice: {
    minHeight: 80,
    borderRadius: radius.lg,
    backgroundColor: colors.surface,
    borderWidth: 2,
    borderColor: colors.primary,
    alignItems: "center",
    justifyContent: "center",
    flexDirection: "row",
    gap: spacing.sm,
    paddingHorizontal: spacing.md,
  },
  choicePicked: { backgroundColor: colors.primary },
  choiceText: { fontWeight: "700", color: colors.primary, textAlign: "center" },
  welcome: { alignItems: "center", gap: spacing.lg },
  sun: {
    width: 112,
    height: 112,
    borderRadius: 56,
    backgroundColor: "#E2A15B",
    alignItems: "center",
    justifyContent: "center",
    shadowColor: "#E2A15B",
    shadowOpacity: 0.4,
    shadowRadius: 24,
    shadowOffset: { width: 0, height: 0 },
  },
  welcomeText: { fontFamily: serif, fontWeight: "700", color: colors.ink, textAlign: "center" },
  footer: { padding: spacing.md, paddingBottom: spacing.lg, width: "100%", maxWidth: 672, alignSelf: "center" },
});
