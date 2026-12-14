import React from "react";
import { StyleSheet, Text, View } from "react-native";
import type { Card } from "../api/types";
import { CATEGORY, memoryTitle } from "../lib/categories";
import { colors, radius, spacing, type } from "../theme";
import { Badge, Banner } from "./ui";

/** The caregiver's view of a card: what to say, the easy question, and the memories it comes from. */
export function CardView({ card }: { card: Card }) {
  return (
    <View style={{ gap: spacing.md }}>
      <View style={styles.badges}>
        <Badge label="Aile onaylı" icon="shield-checkmark-outline" />
        <Badge label={CATEGORY[card.category].name} icon={CATEGORY[card.category].icon} />
      </View>

      <View style={styles.card} accessibilityRole="summary">
        <Text style={styles.heading}>Bugün Birlikte Hatırlayalım</Text>
        <Text style={styles.opener}>{card.opener}</Text>
        <Text style={styles.question}>“{card.question}”</Text>
        {card.choices.length ? (
          <View style={styles.choices}>
            {card.choices.map((choice) => (
              <View key={choice} style={styles.choice}>
                <Text style={styles.choiceText}>{choice}</Text>
              </View>
            ))}
          </View>
        ) : null}
      </View>

      {card.needs_review ? (
        <Banner tone="warning" message="Bu kartın biçimi kontrol gerektiriyor. Okumadan önce gözden geçirin." />
      ) : null}

      <View style={styles.sources}>
        <Text style={styles.sourcesTitle}>Kaynak anı{card.sources.length > 1 ? "lar" : ""}</Text>
        {card.sources.map((source) => (
          <Text key={source.id} style={styles.source}>
            • {memoryTitle(source.memory_text, 90)}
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
  badges: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm },
  card: { backgroundColor: colors.soft, borderRadius: radius.lg, padding: spacing.lg, gap: spacing.md, alignItems: "center" },
  heading: { ...type.title, color: colors.ink, textAlign: "center" },
  opener: { ...type.body, fontSize: 20, lineHeight: 30, color: colors.ink, textAlign: "center" },
  question: { ...type.heading, fontSize: 22, lineHeight: 31, color: colors.primary, textAlign: "center" },
  choices: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm, justifyContent: "center" },
  choice: { backgroundColor: colors.surface, borderRadius: radius.pill, paddingHorizontal: spacing.md, paddingVertical: 10 },
  choiceText: { ...type.label, color: colors.ink },
  sources: { gap: 4 },
  sourcesTitle: { ...type.label, color: colors.muted },
  source: { ...type.small, color: colors.ink },
  origin: { ...type.small, color: colors.muted, marginTop: 4 },
});
