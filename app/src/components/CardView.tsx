import { Ionicons } from "@expo/vector-icons";
import React, { type ComponentProps } from "react";
import { Image, StyleSheet, Text, View } from "react-native";
import { photoUri } from "../api/client";
import type { Card } from "../api/types";
import { CATEGORY, memoryTitle, upper } from "../lib/categories";
import { categoryTint, colors, radius, serif, shadow, spacing, type } from "../theme";
import { Badge, Banner, Tape } from "./ui";

const STEP_COLORS = [colors.accent, colors.primary, colors.honey];

type IconName = ComponentProps<typeof Ionicons>["name"];

function Step({ n, icon, title, children }: { n: number; icon: IconName; title: string; children: React.ReactNode }) {
  return (
    <View style={styles.step}>
      <View style={styles.stepRail}>
        <View style={[styles.stepDot, { backgroundColor: STEP_COLORS[n - 1] }]}>
          <Text style={[styles.stepNumber, n === 3 && { color: colors.ink }]}>{n}</Text>
        </View>
      </View>
      <View style={{ flex: 1, gap: 6 }}>
        <View style={styles.stepTitleRow}>
          <Ionicons name={icon} size={18} color={colors.muted} />
          <Text style={styles.stepTitle}>{upper(title)}</Text>
        </View>
        {children}
      </View>
    </View>
  );
}

/**
 * The caregiver's view of a card, laid out as a short script: what to say, what to ask,
 * and where it comes from. The person never sees this screen; "Birlikte" is theirs.
 */
export function CardView({ card }: { card: Card }) {
  const tint = categoryTint[card.category];
  const photo = card.sources.flatMap((source) => source.photos)[0];
  return (
    <View style={styles.card}>
      <Tape style={{ top: -12 }} />
      {photo ? (
        <View style={styles.photoWrap}>
          <Image source={{ uri: photoUri(photo) }} style={styles.photo} resizeMode="cover" accessibilityLabel="Anının fotoğrafı" />
          <View style={styles.photoNote}>
            <Ionicons name="images-outline" size={16} color={colors.white} />
            <Text style={styles.photoNoteText}>Birlikte ekranında büyük gösterilir</Text>
          </View>
        </View>
      ) : null}
      <View style={styles.badges}>
        <Badge label={CATEGORY[card.category].name} icon={CATEGORY[card.category].icon} />
        <Badge label="Onaylı anıdan" icon="shield-checkmark-outline" />
      </View>

      <Step n={1} icon="person-outline" title="Siz paylaşın">
        <Text style={styles.opener}>{card.opener}</Text>
      </Step>
      <Step n={2} icon="help-circle-outline" title="Sonra sorun">
        <Text style={styles.question}>{card.question}</Text>
        {card.choices.length ? (
          <View style={styles.choices}>
            {card.choices.map((choice) => (
              <View key={choice} style={[styles.choice, { backgroundColor: tint.bg }]}>
                <Text style={[styles.choiceText, { color: tint.fg }]}>{choice}</Text>
              </View>
            ))}
          </View>
        ) : null}
      </Step>
      <Step n={3} icon="ear-outline" title="Dinleyin">
        <Text style={styles.listen}>Her cevap doğrudur. Düzeltmeyin, sohbetin akışına bırakın.</Text>
      </Step>

      {card.needs_review ? (
        <Banner tone="warning" message="Bu kartın biçimi kontrol gerektiriyor. Okumadan önce gözden geçirin." />
      ) : null}

      <View style={styles.sources}>
        <Text style={styles.sourcesTitle}>Kaynak anı{card.sources.length > 1 ? "lar" : ""}</Text>
        {card.sources.map((source) => (
          <Text key={source.id} style={styles.source}>
            “{memoryTitle(source.memory_text, 90)}”
          </Text>
        ))}
        <Text style={styles.origin}>
          {card.origin === "gemini" ? "Yapay zekâ ile hazırlandı ve kontrol edildi." : "Hazır şablondan oluşturuldu."}
        </Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    padding: spacing.lg,
    paddingTop: spacing.lg + 4,
    gap: spacing.md + 2,
    marginTop: spacing.sm,
    ...shadow,
  },
  photoWrap: { borderRadius: radius.md, overflow: "hidden" },
  photo: { width: "100%", aspectRatio: 16 / 9, backgroundColor: colors.paperDeep },
  photoNote: {
    position: "absolute",
    left: 8,
    bottom: 8,
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 999,
    backgroundColor: "rgba(36,59,55,0.7)",
  },
  photoNoteText: { fontSize: 14, fontWeight: "600", color: colors.white },
  badges: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm },
  step: { flexDirection: "row", gap: spacing.md },
  stepRail: { alignItems: "center" },
  stepDot: {
    width: 32,
    height: 32,
    borderRadius: 16,
    alignItems: "center",
    justifyContent: "center",
  },
  stepNumber: { fontSize: 16, fontWeight: "700", color: colors.white },
  stepTitleRow: { flexDirection: "row", alignItems: "center", gap: 6, minHeight: 32 },
  stepTitle: { ...type.small, fontWeight: "700", color: colors.muted, letterSpacing: 0.8 },
  opener: { fontFamily: serif, fontSize: 21, lineHeight: 31, color: colors.ink },
  question: { fontFamily: serif, fontSize: 24, lineHeight: 33, fontWeight: "700", color: colors.primaryDeep },
  choices: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm, marginTop: 4 },
  choice: { borderRadius: radius.pill, paddingHorizontal: spacing.md, paddingVertical: 10 },
  choiceText: { ...type.label },
  listen: { ...type.body, color: colors.ink },
  sources: { gap: 4, borderTopWidth: 1, borderTopColor: colors.border, borderStyle: "dashed", paddingTop: spacing.md },
  sourcesTitle: { ...type.label, color: colors.muted },
  source: { ...type.small, color: colors.ink, fontStyle: "italic" },
  origin: { ...type.small, color: colors.muted, marginTop: 4 },
});
