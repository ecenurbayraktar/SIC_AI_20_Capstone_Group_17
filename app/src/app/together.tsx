import { Ionicons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import { router } from "expo-router";
import * as Speech from "expo-speech";
import React, { useEffect, useState } from "react";
import { Image, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { api, photoUri } from "../api/client";
import type { Card, Photo } from "../api/types";
import { MemoryArt } from "../components/MemoryArt";
import { Banner, Button, EmptyState } from "../components/ui";
import { cardStore } from "../lib/cardStore";
import { useProfiles } from "../lib/ProfileContext";
import { colors, gradients, radius, serif, spacing, TOUCH } from "../theme";

const SIZES = [1, 1.15, 1.3];

/** The photos of the card's source memories, in order. */
function cardPhotos(card: Card | null): Photo[] {
  return card ? card.sources.flatMap((source) => source.photos) : [];
}

/**
 * The view to use with the person: a calm evening background, the memory's old photo
 * shown large in a white frame, one question in very large serif text, optional
 * read-aloud and a larger text size. Choices light up when tapped; none is "correct".
 */
export default function TogetherScreen() {
  const { active } = useProfiles();
  const [card, setCard] = useState<Card | null>(() => cardStore.peek());
  const [picked, setPicked] = useState<string | null>(null);
  const [photoIndex, setPhotoIndex] = useState(0);
  const [size, setSize] = useState(0);
  const [speaking, setSpeaking] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const scale = SIZES[size]!;
  const photos = cardPhotos(card);
  const photo = photos.length ? photos[photoIndex % photos.length] : undefined;
  // The memory the card shares: the one the shown photo belongs to, else the first source.
  const memory = card ? (card.sources.find((s) => s.id === photo?.memory_id) ?? card.sources[0]) : undefined;

  // Clear the handed-over card only after mounting: on the web the first visit loads this
  // screen's code, and React may throw away that first render and start again.
  useEffect(() => cardStore.clear(), []);
  useEffect(() => () => void Speech.stop(), []);

  async function next() {
    if (!active) return;
    void Speech.stop();
    setSpeaking(false);
    setBusy(true);
    setError(null);
    setPicked(null);
    setPhotoIndex(0);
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
    const text = card
      ? [card.opener, memory?.memory_text, card.question].filter(Boolean).join(" ")
      : `${active?.form_of_address ?? ""}, biraz sohbet edelim mi?`;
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
    <LinearGradient colors={gradients.evening} style={{ flex: 1 }}>
      <SafeAreaView style={{ flex: 1 }} edges={["top", "bottom"]}>
        <View style={styles.toolbar}>
          <Pressable accessibilityRole="button" accessibilityLabel="Kapat" onPress={close} style={styles.tool} hitSlop={8}>
            <Ionicons name="close" size={30} color={colors.cream} />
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
            style={[styles.tool, speaking && { backgroundColor: colors.honey, borderColor: colors.honey }]}
          >
            <Ionicons name={speaking ? "stop" : "volume-high-outline"} size={26} color={speaking ? colors.ink : colors.cream} />
          </Pressable>
        </View>

        <ScrollView contentContainerStyle={styles.body}>
          <View style={styles.column}>
            {!active ? (
              <EmptyState icon="person-add-outline" title="Profil yok" text="Önce bir profil oluşturun." />
            ) : card ? (
              <>
                <Text style={[styles.opener, { fontSize: 23 * scale, lineHeight: 33 * scale }]}>{card.opener}</Text>

                {memory ? (
                  <Pressable
                    accessibilityRole={photos.length > 1 ? "button" : "summary"}
                    accessibilityLabel={photos.length > 1 ? `Sonraki fotoğraf. ${memory.memory_text}` : memory.memory_text}
                    disabled={photos.length < 2}
                    onPress={() => setPhotoIndex((i) => i + 1)}
                    style={styles.frame}
                  >
                    {photo ? (
                      <Image
                        source={{ uri: photoUri(photo) }}
                        style={styles.photo}
                        resizeMode="cover"
                        accessibilityIgnoresInvertColors
                      />
                    ) : (
                      <MemoryArt memory={memory} photo={undefined} iconSize={56} style={{ aspectRatio: 16 / 9 }} />
                    )}
                    {photo?.caption ? <Text style={styles.photoCaption}>{photo.caption}</Text> : null}
                    {photos.length > 1 ? (
                      <View style={styles.dots}>
                        {photos.map((p, i) => (
                          <View key={p.id} style={[styles.dot, i === photoIndex % photos.length && styles.dotOn]} />
                        ))}
                      </View>
                    ) : null}
                    <Text style={[styles.memoryText, { fontSize: 22 * scale, lineHeight: 32 * scale }]}>
                      {memory.memory_text}
                    </Text>
                  </Pressable>
                ) : null}

                <Text style={[styles.question, { fontSize: 32 * scale, lineHeight: 43 * scale }]}>{card.question}</Text>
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
                        {picked === choice ? <Ionicons name="heart" size={28 * scale} color={colors.ink} /> : null}
                        <Text style={[styles.choiceText, { fontSize: 25 * scale }, picked === choice && { color: colors.ink }]}>
                          {choice}
                        </Text>
                      </Pressable>
                    ))}
                  </View>
                ) : null}
              </>
            ) : (
              <View style={styles.welcome}>
                <View style={styles.glow}>
                  <View style={styles.sun}>
                    <Ionicons name="heart" size={52} color={colors.cream} />
                  </View>
                </View>
                <Text style={[styles.welcomeText, { fontSize: 38 * scale, lineHeight: 50 * scale }]}>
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
              variant={card ? "light" : "accent"}
              busy={busy}
              onPress={next}
            />
          </View>
        ) : null}
      </SafeAreaView>
    </LinearGradient>
  );
}

const CREAM_FAINT = "rgba(255,246,230,0.14)";

const styles = StyleSheet.create({
  toolbar: { flexDirection: "row", alignItems: "center", gap: spacing.sm, paddingHorizontal: spacing.md, paddingTop: spacing.sm },
  tool: {
    width: TOUCH,
    height: TOUCH,
    borderRadius: TOUCH / 2,
    backgroundColor: CREAM_FAINT,
    alignItems: "center",
    justifyContent: "center",
    borderWidth: 1,
    borderColor: "rgba(255,246,230,0.25)",
  },
  toolText: { fontSize: 18, fontWeight: "700", color: colors.cream },
  body: { flexGrow: 1, justifyContent: "center", padding: spacing.lg, paddingTop: spacing.md, alignItems: "center" },
  column: { width: "100%", maxWidth: 640, gap: spacing.lg },
  frame: {
    backgroundColor: colors.cream,
    padding: 12,
    paddingBottom: 14,
    borderRadius: 8,
    transform: [{ rotate: "-1deg" }],
    shadowColor: "#000",
    shadowOpacity: 0.35,
    shadowRadius: 24,
    shadowOffset: { width: 0, height: 12 },
    elevation: 8,
    gap: 10,
  },
  photo: { width: "100%", aspectRatio: 4 / 3, borderRadius: 4, backgroundColor: "#D8CDB8" },
  memoryText: { fontFamily: serif, color: colors.ink, paddingHorizontal: 4, paddingTop: 2 },
  photoCaption: { fontFamily: serif, fontSize: 20, lineHeight: 26, color: colors.ink, textAlign: "center", fontStyle: "italic" },
  dots: { flexDirection: "row", justifyContent: "center", gap: 8 },
  dot: { width: 10, height: 10, borderRadius: 5, backgroundColor: "#D8CDB8" },
  dotOn: { backgroundColor: colors.accent },
  opener: { fontFamily: serif, color: "#E4EEE9", textAlign: "center" },
  question: { fontFamily: serif, fontWeight: "700", color: colors.cream, textAlign: "center" },
  choices: { gap: spacing.md },
  choice: {
    minHeight: 76,
    borderRadius: radius.pill,
    backgroundColor: CREAM_FAINT,
    borderWidth: 2,
    borderColor: "rgba(255,246,230,0.55)",
    alignItems: "center",
    justifyContent: "center",
    flexDirection: "row",
    gap: spacing.sm,
    paddingHorizontal: spacing.lg,
  },
  choicePicked: { backgroundColor: colors.honey, borderColor: colors.honey },
  choiceText: { fontWeight: "700", color: colors.cream, textAlign: "center" },
  welcome: { alignItems: "center", gap: spacing.xl },
  glow: {
    width: 168,
    height: 168,
    borderRadius: 84,
    backgroundColor: "rgba(232,176,75,0.18)",
    alignItems: "center",
    justifyContent: "center",
  },
  sun: {
    width: 112,
    height: 112,
    borderRadius: 56,
    backgroundColor: colors.accent,
    alignItems: "center",
    justifyContent: "center",
  },
  welcomeText: { fontFamily: serif, fontWeight: "700", color: colors.cream, textAlign: "center" },
  footer: { padding: spacing.md, paddingBottom: spacing.lg, width: "100%", maxWidth: 672, alignSelf: "center" },
});
