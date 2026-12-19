import { Ionicons } from "@expo/vector-icons";
import { router } from "expo-router";
import React, { type ComponentProps } from "react";
import {
  ActivityIndicator,
  Pressable,
  ScrollView,
  StyleSheet,
  Switch,
  Text,
  TextInput,
  View,
  type StyleProp,
  type TextInputProps,
  type ViewStyle,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { upper } from "../lib/categories";
import { useWide } from "../lib/useLayout";
import { colors, radius, serif, shadowSoft, spacing, TOUCH, type } from "../theme";

type IconName = ComponentProps<typeof Ionicons>["name"];

/**
 * Page frame: safe area, background and a centred column that stays readable on wide web windows.
 * `width="wide"` lets album-like pages use more of a desktop window; forms and reading pages keep the narrow column.
 */
export function Screen({
  children,
  scroll = true,
  edges = ["top"],
  width = "narrow",
}: {
  children: React.ReactNode;
  scroll?: boolean;
  edges?: ("top" | "bottom")[];
  width?: "narrow" | "wide";
}) {
  const wide = useWide();
  const body = (
    <View style={[styles.column, wide && styles.columnDesktop, wide && width === "wide" && styles.columnWide]}>
      {children}
    </View>
  );
  return (
    <SafeAreaView style={styles.screen} edges={edges}>
      {scroll ? (
        <ScrollView contentContainerStyle={[styles.scroll, wide && styles.scrollDesktop]} keyboardShouldPersistTaps="handled">
          {body}
        </ScrollView>
      ) : (
        <View style={[styles.scroll, wide && styles.scrollDesktop, { flex: 1 }]}>{body}</View>
      )}
    </SafeAreaView>
  );
}

/** Title row with an optional back button, as in the design's inner screens. */
export function Header({
  title,
  back = false,
  right,
  eyebrow,
}: {
  title: string;
  back?: boolean;
  right?: React.ReactNode;
  eyebrow?: string;
}) {
  if (!back) {
    return (
      <View style={styles.header}>
        <View style={{ flex: 1 }}>
          {eyebrow ? <Text style={styles.eyebrow}>{upper(eyebrow)}</Text> : null}
          <Text accessibilityRole="header" style={styles.pageTitle}>
            {title}
          </Text>
        </View>
        {right}
      </View>
    );
  }
  return (
    <View style={styles.header}>
      {back ? (
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Geri"
          onPress={() => (router.canGoBack() ? router.back() : router.replace("/"))}
          style={styles.iconButton}
          hitSlop={8}
        >
          <Ionicons name="chevron-back" size={26} color={colors.ink} />
        </Pressable>
      ) : null}
      <Text accessibilityRole="header" style={[styles.headerTitle, back && { textAlign: "center" }]} numberOfLines={1}>
        {title}
      </Text>
      {back ? <View style={styles.headerSlot}>{right}</View> : right}
    </View>
  );
}

export function Logo() {
  return (
    <View style={styles.logo} accessibilityRole="header" accessibilityLabel="HatıranYeter">
      <View style={styles.logoMark}>
        <Ionicons name="heart" size={15} color={colors.cream} />
      </View>
      <Text style={styles.logoText}>
        Hatıran<Text style={{ color: colors.accent }}>Yeter</Text>
      </Text>
    </View>
  );
}

type ButtonVariant = "primary" | "accent" | "soft" | "light" | "danger" | "plain";

export function Button({
  title,
  onPress,
  icon,
  variant = "primary",
  disabled = false,
  busy = false,
  large = false,
  style,
}: {
  title: string;
  onPress: () => void;
  icon?: IconName;
  variant?: ButtonVariant;
  disabled?: boolean;
  busy?: boolean;
  large?: boolean;
  style?: StyleProp<ViewStyle>;
}) {
  const palette = {
    primary: { bg: colors.primary, pressed: colors.primaryPressed, fg: colors.white },
    accent: { bg: colors.accent, pressed: colors.accentPressed, fg: colors.white },
    soft: { bg: colors.soft, pressed: colors.softPressed, fg: colors.primaryDeep },
    light: { bg: colors.cream, pressed: "#F2E6CF", fg: colors.primaryDeep },
    danger: { bg: colors.dangerSoft, pressed: "#F1CEC8", fg: colors.danger },
    plain: { bg: "transparent", pressed: colors.soft, fg: colors.primary },
  }[variant];
  const inactive = disabled || busy;
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ disabled: inactive, busy }}
      disabled={inactive}
      onPress={onPress}
      style={({ pressed }) => [
        styles.button,
        large && styles.buttonLarge,
        (variant === "primary" || variant === "accent") && !inactive && shadowSoft,
        { backgroundColor: pressed ? palette.pressed : palette.bg, opacity: inactive ? 0.55 : 1 },
        style,
      ]}
    >
      {busy ? (
        <ActivityIndicator color={palette.fg} />
      ) : icon ? (
        <Ionicons name={icon} size={large ? 30 : 24} color={palette.fg} />
      ) : null}
      <Text style={[styles.buttonText, large && styles.buttonTextLarge, { color: palette.fg }]}>{title}</Text>
    </Pressable>
  );
}

export function Surface({
  children,
  style,
  tone = "white",
}: {
  children: React.ReactNode;
  style?: StyleProp<ViewStyle>;
  tone?: "white" | "soft";
}) {
  return (
    <View style={[styles.surface, tone === "soft" && styles.surfaceSoft, style]}>
      {children}
    </View>
  );
}

export function Chip({
  label,
  selected = false,
  onPress,
  icon,
}: {
  label: string;
  selected?: boolean;
  onPress?: () => void;
  icon?: IconName;
}) {
  const fg = selected ? colors.cream : colors.ink;
  return (
    <Pressable
      accessibilityRole={onPress ? "button" : "text"}
      accessibilityState={{ selected }}
      disabled={!onPress}
      onPress={onPress}
      style={[styles.chip, selected && styles.chipSelected]}
    >
      {icon ? <Ionicons name={icon} size={18} color={fg} /> : null}
      <Text style={[styles.chipText, { color: fg }]}>{label}</Text>
    </Pressable>
  );
}

export function Badge({ label, icon, tone = "soft" }: { label: string; icon?: IconName; tone?: "soft" | "warning" }) {
  const warning = tone === "warning";
  const fg = warning ? colors.warning : colors.primaryDeep;
  return (
    <View style={[styles.badge, { backgroundColor: warning ? colors.warningSoft : colors.soft }]}>
      {icon ? <Ionicons name={icon} size={16} color={fg} /> : null}
      <Text style={[styles.badgeText, { color: fg }]}>{label}</Text>
    </View>
  );
}

export function Banner({ message, tone = "danger", onRetry }: { message: string; tone?: "danger" | "warning" | "info"; onRetry?: () => void }) {
  const palette = {
    danger: { bg: colors.dangerSoft, fg: colors.danger, icon: "alert-circle-outline" as IconName },
    warning: { bg: colors.warningSoft, fg: colors.warning, icon: "information-circle-outline" as IconName },
    info: { bg: colors.soft, fg: colors.primaryDeep, icon: "information-circle-outline" as IconName },
  }[tone];
  return (
    <View accessibilityRole="alert" style={[styles.banner, { backgroundColor: palette.bg }]}>
      <Ionicons name={palette.icon} size={24} color={palette.fg} />
      <Text style={[styles.bannerText, { color: palette.fg }]}>{message}</Text>
      {onRetry ? (
        <Pressable accessibilityRole="button" onPress={onRetry} hitSlop={8}>
          <Text style={[styles.bannerAction, { color: palette.fg }]}>Tekrar dene</Text>
        </Pressable>
      ) : null}
    </View>
  );
}

export function Field({ label, required, hint, ...input }: TextInputProps & { label: string; required?: boolean; hint?: string }) {
  return (
    <View style={styles.field}>
      <Text style={styles.fieldLabel}>
        {label}
        {required ? <Text style={{ color: colors.danger }}> *</Text> : null}
      </Text>
      <TextInput
        accessibilityLabel={label}
        placeholderTextColor={colors.muted}
        {...input}
        style={[styles.input, input.multiline && styles.inputMultiline]}
      />
      {hint ? <Text style={styles.hint}>{hint}</Text> : null}
    </View>
  );
}

export function ToggleRow({
  title,
  description,
  value,
  onValueChange,
}: {
  title: string;
  description?: string;
  value: boolean;
  onValueChange: (value: boolean) => void;
}) {
  return (
    <View style={styles.toggleRow}>
      <View style={{ flex: 1 }}>
        <Text style={styles.fieldLabel}>{title}</Text>
        {description ? <Text style={styles.hint}>{description}</Text> : null}
      </View>
      <Switch
        accessibilityLabel={title}
        value={value}
        onValueChange={onValueChange}
        trackColor={{ true: colors.primary, false: colors.border }}
        thumbColor={colors.white}
      />
    </View>
  );
}

export function Loading({ label = "Yükleniyor…" }: { label?: string }) {
  return (
    <View style={styles.center}>
      <ActivityIndicator size="large" color={colors.primary} />
      <Text style={styles.muted}>{label}</Text>
    </View>
  );
}

export function EmptyState({ icon, title, text, action }: { icon: IconName; title: string; text: string; action?: React.ReactNode }) {
  return (
    <Surface style={styles.empty}>
      <View style={styles.emptyIcon}>
        <Ionicons name={icon} size={36} color={colors.accent} />
      </View>
      <Text style={[type.heading, { color: colors.ink, textAlign: "center" }]}>{title}</Text>
      <Text style={[styles.muted, { textAlign: "center" }]}>{text}</Text>
      {action}
    </Surface>
  );
}

export function SectionTitle({ icon, title, right }: { icon?: IconName; title: string; right?: React.ReactNode }) {
  return (
    <View style={styles.sectionTitle}>
      {icon ? <Ionicons name={icon} size={22} color={colors.accent} /> : null}
      <Text style={[type.heading, { color: colors.ink, flex: 1 }]}>{title}</Text>
      {right}
    </View>
  );
}

/**
 * Side-by-side columns on wide windows; on a phone the children simply follow each other.
 * Give each column as one child (a View or a fragment); `weights` sets their relative widths.
 */
export function Columns({ children, weights = [] }: { children: React.ReactNode; weights?: number[] }) {
  const wide = useWide();
  if (!wide) return <>{children}</>;
  return (
    <View style={styles.columns}>
      {React.Children.toArray(children).map((child, i) => (
        <View key={i} style={[styles.columnsItem, { flex: weights[i] ?? 1 }]}>
          {child}
        </View>
      ))}
    </View>
  );
}

/** Filter chips: one swipeable row on a phone, wrapped lines on a wide window where a mouse cannot swipe. */
export function ChipRow({ children }: { children: React.ReactNode }) {
  const wide = useWide();
  if (wide) return <View style={styles.chipWrap}>{children}</View>;
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chipRow}>
      {children}
    </ScrollView>
  );
}

/** Small uppercase line above a title, like the date written at the top of an album page. */
export function Eyebrow({ children, color = colors.accent }: { children: string; color?: string }) {
  return <Text style={[styles.eyebrow, { color }]}>{upper(children)}</Text>;
}

/** A strip of paper tape, as if a photo or note were stuck into the album. */
export function Tape({ style }: { style?: StyleProp<ViewStyle> }) {
  return <View pointerEvents="none" style={[styles.tape, style]} />;
}

export const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.background },
  scroll: { padding: spacing.md, paddingTop: spacing.sm, paddingBottom: spacing.xl + spacing.md, alignItems: "center" },
  scrollDesktop: { paddingHorizontal: spacing.xl, paddingTop: spacing.lg },
  column: { width: "100%", maxWidth: 640, gap: spacing.md },
  columnDesktop: { maxWidth: 720 },
  columnWide: { maxWidth: 1120 },
  columns: { flexDirection: "row", alignItems: "flex-start", gap: spacing.xl },
  columnsItem: { minWidth: 0, gap: spacing.md },
  chipRow: { gap: spacing.sm, paddingVertical: 2 },
  chipWrap: { flexDirection: "row", flexWrap: "wrap", gap: spacing.sm },
  header: { flexDirection: "row", alignItems: "center", gap: spacing.sm, minHeight: TOUCH },
  headerTitle: { ...type.heading, fontSize: 24, color: colors.ink, flex: 1 },
  headerSlot: { width: TOUCH, height: TOUCH, alignItems: "center", justifyContent: "center" },
  pageTitle: { ...type.display, color: colors.ink },
  eyebrow: { ...type.eyebrow, color: colors.accent },
  iconButton: {
    width: TOUCH,
    height: TOUCH,
    borderRadius: TOUCH / 2,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: colors.surface,
    borderWidth: 1,
    borderColor: colors.border,
  },
  logo: { flexDirection: "row", alignItems: "center", gap: spacing.sm },
  logoMark: {
    width: 30,
    height: 30,
    borderRadius: 15,
    backgroundColor: colors.accent,
    alignItems: "center",
    justifyContent: "center",
  },
  logoText: { fontFamily: serif, fontSize: 22, fontWeight: "700", color: colors.ink },
  button: {
    minHeight: TOUCH,
    borderRadius: radius.pill,
    paddingHorizontal: spacing.lg,
    paddingVertical: spacing.sm,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: spacing.sm,
  },
  buttonLarge: { minHeight: 68 },
  buttonText: { ...type.label, fontSize: 19 },
  buttonTextLarge: { fontSize: 24, lineHeight: 30 },
  surface: {
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    borderWidth: 1,
    borderColor: colors.border,
    padding: spacing.md + 2,
    ...shadowSoft,
  },
  surfaceSoft: { backgroundColor: colors.paperDeep, borderColor: colors.paperDeep, shadowOpacity: 0, elevation: 0 },
  chip: {
    minHeight: 44,
    paddingHorizontal: spacing.md,
    borderRadius: radius.pill,
    backgroundColor: colors.surface,
    borderWidth: 1.5,
    borderColor: colors.border,
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
  },
  chipSelected: { backgroundColor: colors.primaryDeep, borderColor: colors.primaryDeep },
  chipText: { ...type.label, fontSize: 16 },
  badge: {
    alignSelf: "flex-start",
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: radius.pill,
  },
  badgeText: { fontSize: 14, fontWeight: "600" },
  banner: { flexDirection: "row", alignItems: "center", gap: spacing.sm, padding: spacing.md, borderRadius: radius.md },
  bannerText: { ...type.small, flex: 1, fontWeight: "500" },
  bannerAction: { fontSize: 16, fontWeight: "700", textDecorationLine: "underline" },
  field: { gap: 6 },
  fieldLabel: { ...type.label, color: colors.ink },
  input: {
    ...type.body,
    color: colors.ink,
    backgroundColor: colors.surface,
    borderWidth: 1.5,
    borderColor: colors.border,
    borderRadius: radius.sm,
    paddingHorizontal: spacing.md,
    paddingVertical: 12,
    minHeight: TOUCH,
  },
  inputMultiline: { minHeight: 140, textAlignVertical: "top" },
  hint: { ...type.small, color: colors.muted },
  toggleRow: { flexDirection: "row", alignItems: "center", gap: spacing.md },
  center: { alignItems: "center", justifyContent: "center", gap: spacing.sm, padding: spacing.xl },
  muted: { ...type.body, color: colors.muted },
  empty: { alignItems: "center", gap: spacing.sm, paddingVertical: spacing.lg },
  emptyIcon: {
    width: 72,
    height: 72,
    borderRadius: 36,
    backgroundColor: colors.accentSoft,
    alignItems: "center",
    justifyContent: "center",
  },
  sectionTitle: { flexDirection: "row", alignItems: "center", gap: spacing.sm, marginTop: spacing.sm },
  tape: {
    position: "absolute",
    top: -12,
    alignSelf: "center",
    width: 96,
    height: 26,
    backgroundColor: colors.tape,
    transform: [{ rotate: "-3deg" }],
    zIndex: 2,
  },
});
