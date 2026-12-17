import { router } from "expo-router";
import React, { useState } from "react";
import { Text, View } from "react-native";
import { api } from "../../api/client";
import type { Label, Prediction } from "../../api/types";
import { LabelPicker } from "../../components/LabelPicker";
import { PhotoStrip } from "../../components/PhotoStrip";
import {
  Banner,
  Button,
  Chip,
  EmptyState,
  Field,
  Header,
  Screen,
  SectionTitle,
  Surface,
  ToggleRow,
  styles,
} from "../../components/ui";
import { PROMPTS } from "../../lib/categories";
import { pickPhoto, type PickedPhoto } from "../../lib/pickPhoto";
import { useProfiles } from "../../lib/ProfileContext";
import { colors, type } from "../../theme";

export default function NewMemoryScreen() {
  const { active, refresh } = useProfiles();
  const [text, setText] = useState("");
  const [suggestion, setSuggestion] = useState<Prediction | null>(null);
  const [labels, setLabels] = useState<Label[] | null>(null);
  const [approved, setApproved] = useState(false);
  const [sensitive, setSensitive] = useState(false);
  const [photos, setPhotos] = useState<(PickedPhoto & { key: string })[]>([]);
  const [busy, setBusy] = useState<"suggest" | "save" | null>(null);
  const [error, setError] = useState<string | null>(null);

  if (!active) {
    return (
      <Screen>
        <Header title="Yeni Anı" back />
        <EmptyState icon="person-add-outline" title="Profil yok" text="Önce Aile sekmesinden bir profil oluşturun." />
      </Screen>
    );
  }

  const trimmed = text.trim();

  async function suggest() {
    setBusy("suggest");
    setError(null);
    try {
      const prediction = await api.classify(trimmed);
      setSuggestion(prediction);
      setLabels(prediction.labels);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(null);
    }
  }

  async function addPhoto() {
    setError(null);
    try {
      const picked = await pickPhoto();
      if (picked) setPhotos((list) => [...list, { ...picked, key: `${Date.now()}-${list.length}` }]);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  async function save() {
    if (!active) return;
    setBusy("save");
    setError(null);
    try {
      // Labels are sent only when the caregiver changed the suggestion; otherwise the backend keeps its own.
      const changed = labels && suggestion && labels.join() !== suggestion.labels.join();
      const memory = await api.createMemory(active.id, {
        memory_text: trimmed,
        sensitive,
        approval_status: approved ? "approved" : "pending",
        ...(changed || (labels && !suggestion) ? { labels: labels! } : {}),
      });
      // The memory is saved first; a photo that fails to upload can be added again on its page.
      for (const photo of photos) {
        await api.addPhoto(memory.id, photo.data).catch(() => undefined);
      }
      await refresh();
      router.replace({ pathname: "/memory/[id]", params: { id: String(memory.id) } });
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
      setBusy(null);
    }
  }

  return (
    <Screen edges={["top", "bottom"]}>
      <Header title="Yeni Anı" back />
      <Text style={[type.body, { color: colors.muted }]}>
        {active.form_of_address} ile paylaştığınız bir anıyı yazın. Kim vardı, neredeydiniz, ne yapıyordunuz? İki üç cümle yeter.
      </Text>

      {!text ? (
        <View style={{ gap: 8 }}>
          <Text style={styles.hint}>Nereden başlayacağınızı bilemiyorsanız birine dokunun:</Text>
          <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
            {PROMPTS.map((prompt) => (
              <Chip key={prompt} label={`${prompt.trim()}…`} icon="pencil-outline" onPress={() => setText(prompt)} />
            ))}
          </View>
        </View>
      ) : null}

      <Field
        label="Anı"
        required
        multiline
        value={text}
        onChangeText={(value) => {
          setText(value);
          setSuggestion(null);
          setLabels(null);
        }}
        placeholder="Örneğin: Dedemle sabah erken kalkıp iskeleye giderdik, birlikte balık tutardık."
        maxLength={2000}
      />

      <Surface style={{ gap: 12 }}>
        <SectionTitle icon="images-outline" title="Eski bir fotoğraf" />
        <Text style={styles.hint}>
          İsteğe bağlı. O günden bir fotoğraf varsa ekleyin: Birlikte ekranında sohbetle birlikte büyük gösterilir.
        </Text>
        <PhotoStrip
          photos={photos.map((p, i) => ({ key: p.key, uri: p.uri, label: `${i + 1}.` }))}
          onAdd={() => void addPhoto()}
          onRemove={(key) => setPhotos((list) => list.filter((p) => p.key !== key))}
        />
      </Surface>

      <Surface style={{ gap: 12 }}>
        <Text style={styles.fieldLabel}>Kategori</Text>
        {labels ? (
          <>
            <Text style={styles.hint}>Uygulamanın önerisi seçili. Yanlışsa dokunarak değiştirin.</Text>
            {suggestion?.needs_review ? (
              <Banner tone="warning" message="Öneriden emin değiliz. Lütfen kategoriyi kontrol edin." />
            ) : null}
            <LabelPicker value={labels} onChange={setLabels} />
          </>
        ) : (
          <>
            <Text style={styles.hint}>Anıyı yazdıktan sonra uygulama bir kategori önerir.</Text>
            <Button title="Kategori Önerisi Al" icon="sparkles-outline" variant="soft" disabled={!trimmed} busy={busy === "suggest"} onPress={suggest} />
          </>
        )}
      </Surface>

      <Surface style={{ gap: 16 }}>
        <ToggleRow
          title="Sohbette kullanılabilir"
          description="Onaylı anılardan sohbet kartı hazırlanır. Bunu sonra da yapabilirsiniz."
          value={approved}
          onValueChange={setApproved}
        />
        <ToggleRow
          title="Hassas anı"
          description="Hassas anılar hiçbir sohbet kartında kullanılmaz."
          value={sensitive}
          onValueChange={setSensitive}
        />
      </Surface>

      {error ? <Banner message={error} /> : null}
      <Button title="Albüme Ekle" icon="checkmark" variant="accent" large disabled={!trimmed} busy={busy === "save"} onPress={save} />
    </Screen>
  );
}
