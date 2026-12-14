import { Ionicons } from "@expo/vector-icons";
import React, { type ComponentProps } from "react";
import { StyleSheet, Text, View } from "react-native";
import type { Card } from "../api/types";
import { CATEGORY, memoryTitle } from "../lib/categories";
import { categoryTint, colors, radius, serif, spacing, type } from "../theme";
import { Badge, Banner } from "./ui";

type IconName = ComponentProps<typeof Ionicons>["name"];

function Step({ n, icon, title, children }: { n: number; icon: IconName; title: string; children: React.ReactNode }) {
  return (
    <View style={styles.step}>
      <View style={styles.stepRail}>
        <View style={styles.stepDot}>
          <Text style={styles.stepNumber}>{n}</Text>
        </View>
      </View>
      <View style={{ flex: 1, gap: 6 }}>
        <View style={styles.stepTitleRow}>
          <Ionicons name={icon} size={18} color={colors.muted} />
          <Text style={styles.stepTitle}>{title}</Text>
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
  return (
    <View style={[styles.card, { borderTopColor: tint.fg }]}>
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
    borderWidth: 1,
    borderColor: colors.border,
    borderTopWidth: 6,
    padding: spacing.lg,
    gap: spacing.md,
  },
  badges: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm },
  step: { flexDirection: "row", gap: spacing.md },
  stepRail: { alignItems: "center" },
  stepDot: {
    width: 30,
    height: 30,
    borderRadius: 15,
    backgroundColor: colors.soft,
    alignItems: "center",
    justifyContent: "center",
  },
  stepNumber: { fontSize: 15, fontWeight: "700", color: colors.primary },
  stepTitleRow: { flexDirection: "row", alignItems: "center", gap: 6, minHeight: 30 },
  stepTitle: { ...type.small, fontWeight: "700", color: colors.muted, textTransform: "uppercase", letterSpacing: 0.8 },
  opener: { fontFamily: serif, fontSize: 21, lineHeight: 31, color: colors.ink },
  question: { fontFamily: serif, fontSize: 23, lineHeight: 33, fontWeight: "700", color: colors.primary },
  choices: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm, marginTop: 4 },
  choice: { borderRadius: radius.pill, paddingHorizontal: spacing.md, paddingVertical: 10 },
  choiceText: { ...type.label },
  listen: { ...type.body, color: colors.ink },
  sources: { gap: 4, borderTopWidth: 1, borderTopColor: colors.border, paddingTop: spacing.md },
  sourcesTitle: { ...type.label, color: colors.muted },
  source: { ...type.small, color: colors.ink, fontStyle: "italic" },
  origin: { ...type.small, color: colors.muted, marginTop: 4 },
});
