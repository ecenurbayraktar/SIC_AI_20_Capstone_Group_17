import React from "react";
import { StyleSheet, View } from "react-native";
import type { Label } from "../api/types";
import { CATEGORY, LABELS, toggleLabel } from "../lib/categories";
import { Chip } from "./ui";

/** Multi-select categories; choosing "Diğer" clears the others, as the labeling guide requires. */
export function LabelPicker({ value, onChange }: { value: Label[]; onChange: (labels: Label[]) => void }) {
  return (
    <View style={styles.row} accessibilityRole="radiogroup">
      {LABELS.map((label) => (
        <Chip
          key={label}
          label={CATEGORY[label].name}
          icon={CATEGORY[label].icon}
          selected={value.includes(label)}
          onPress={() => onChange(toggleLabel(value, label))}
        />
      ))}
    </View>
  );
}

const styles = StyleSheet.create({ row: { flexDirection: "row", flexWrap: "wrap", gap: 8 } });
