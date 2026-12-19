import { router, useLocalSearchParams } from "expo-router";
import React, { useState } from "react";
import { StyleSheet, Text, View } from "react-native";
import { api, photoUri } from "../../api/client";
import type { Label, MemoryUpdate } from "../../api/types";
import { LabelPicker } from "../../components/LabelPicker";
import { Polaroid, PolaroidText } from "../../components/MemoryArt";
import { PhotoStrip } from "../../components/PhotoStrip";
import {
  Badge,
  Banner,
  Button,
  Columns,
  Field,
  Header,
  Loading,
  Screen,
  SectionTitle,
  Surface,
  ToggleRow,
  styles as ui,
} from "../../components/ui";
import { APPROVAL, INELIGIBLE } from "../../lib/categories";
import { pickPhoto } from "../../lib/pickPhoto";
import { useProfiles } from "../../lib/ProfileContext";
import { useFocusData } from "../../lib/useFocusData";
import { colors, spacing, type } from "../../theme";

export default function MemoryDetailScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const memoryId = Number(id);
  const { refresh } = useProfiles();
  const memory = useFocusData(() => api.getMemory(memoryId), memoryId);
  const eligibility = useFocusData(() => api.memoryEligibility(memoryId), memoryId);
  const [editing, setEditing] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [photoBusy, setPhotoBusy] = useState(false);
  const [confirmPhoto, setConfirmPhoto] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function update(body: MemoryUpdate) {
    setBusy(true);
    setError(null);
    try {
      memory.setData(await api.updateMemory(memoryId, body));
      await eligibility.reload();
      await refresh();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  async function addPhoto() {
    setError(null);
    try {
      const picked = await pickPhoto();
      if (!picked) return;
      setPhotoBusy(true);
      await api.addPhoto(memoryId, picked.data);
      await memory.reload();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setPhotoBusy(false);
    }
  }

  async function removePhoto(photoId: number) {
    setPhotoBusy(true);
    setError(null);
    try {
      await api.deletePhoto(photoId);
      setConfirmPhoto(null);
      await memory.reload();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setPhotoBusy(false);
    }
  }

  async function remove() {
    setBusy(true);
    try {
      await api.deleteMemory(memoryId);
      await refresh();
      router.back();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
      setBusy(false);
    }
  }

  const m = memory.data;
  if (!m) {
    return (
      <Screen>
        <Header title="Anı" back />
        {memory.error ? <Banner message={memory.error} onRetry={memory.reload} /> : <Loading />}
      </Screen>
    );
  }

  const approved = m.approval_status === "approved";
  const reasons = eligibility.data?.reasons ?? [];

  return (
    <Screen edges={["top", "bottom"]} width="wide">
      <Header title="Anı" back />
      <View style={styles.badges}>
        <Badge
          label={APPROVAL[m.approval_status]}
          tone={approved ? "soft" : "warning"}
          icon={approved ? "shield-checkmark-outline" : "time-outline"}
        />
        {m.is_synthetic ? <Badge label="Örnek veri" /> : null}
      </View>

      {/* Desktop: the album page and its photos on the left, its settings on the right. */}
      <Columns weights={[1.2, 1]}>
        <>
          {editing === null ? (
            <View style={{ gap: spacing.sm, paddingTop: spacing.sm }}>
              <Polaroid memory={m} tilt={-0.8}>
                <PolaroidText lines={40}>{m.memory_text}</PolaroidText>
              </Polaroid>
              <Button
                title="Metni Düzenle"
                icon="create-outline"
                variant="plain"
                onPress={() => setEditing(m.memory_text)}
                style={{ alignSelf: "center" }}
              />
            </View>
          ) : (
            <Surface style={{ gap: spacing.sm }}>
              <Field label="Anı" multiline value={editing} onChangeText={setEditing} maxLength={2000} />
              <Text style={ui.hint}>Metni değiştirirseniz kategori yeniden önerilir ve anı tekrar onay bekler.</Text>
              <View style={styles.row}>
                <Button title="Vazgeç" variant="soft" onPress={() => setEditing(null)} style={{ flex: 1 }} />
                <Button
                  title="Kaydet"
                  disabled={!editing.trim()}
                  busy={busy}
                  onPress={async () => {
                    await update({ memory_text: editing.trim() });
                    setEditing(null);
                  }}
                  style={{ flex: 1 }}
                />
              </View>
            </Surface>
          )}

          <Surface style={{ gap: 12 }}>
            <SectionTitle icon="images-outline" title="Fotoğraflar" />
            <Text style={ui.hint}>
              Eski bir aile fotoğrafı ekleyin. Birlikte ekranında sohbet kartıyla birlikte büyük gösterilir.
            </Text>
            <PhotoStrip
              photos={m.photos.map((photo, i) => ({ key: String(photo.id), uri: photoUri(photo), label: `${i + 1}.` }))}
              adding={photoBusy}
              onAdd={() => void addPhoto()}
              onRemove={(key) => setConfirmPhoto(Number(key))}
            />
            {confirmPhoto !== null ? (
              <View style={{ gap: spacing.sm }}>
                <Text style={[type.body, { color: colors.ink }]}>Bu fotoğraf silinsin mi? Geri alınamaz.</Text>
                <View style={styles.row}>
                  <Button title="Vazgeç" variant="soft" onPress={() => setConfirmPhoto(null)} style={{ flex: 1 }} />
                  <Button
                    title="Sil"
                    variant="danger"
                    icon="trash-outline"
                    busy={photoBusy}
                    onPress={() => void removePhoto(confirmPhoto)}
                    style={{ flex: 1 }}
                  />
                </View>
              </View>
            ) : null}
          </Surface>
        </>

        <>
          <Surface style={{ gap: 12 }}>
            <Text style={ui.fieldLabel}>Kategori</Text>
            <Text style={ui.hint}>
              {m.label_source === "caregiver"
                ? "Sizin seçtiğiniz kategori."
                : "Uygulamanın önerisi. Yanlışsa dokunarak düzeltin."}
            </Text>
            {m.label_source === "model" && m.suggestion.needs_review ? (
              <Banner tone="warning" message="Öneriden emin değiliz. Lütfen kategoriyi kontrol edin." />
            ) : null}
            <LabelPicker value={m.labels} onChange={(labels: Label[]) => void update({ labels })} />
          </Surface>

          <Surface style={{ gap: 16 }}>
            <ToggleRow
              title="Sohbette kullanılabilir"
              description="Onaylı anılar sohbet kartlarında kullanılabilir."
              value={approved}
              onValueChange={(value) => void update({ approval_status: value ? "approved" : "pending" })}
            />
            <ToggleRow
              title="Hassas anı"
              description="Hassas anılar hiçbir sohbet kartında kullanılmaz."
              value={m.sensitive}
              onValueChange={(sensitive) => void update({ sensitive })}
            />
          </Surface>

          {error ? <Banner message={error} /> : null}

          {eligibility.data?.eligible ? (
            <Button
              title="Sohbet Kartı Hazırla"
              icon="chatbubble-ellipses-outline"
              variant="accent"
              large
              onPress={() => router.navigate({ pathname: "/chat", params: { memoryId: `${m.id}-${Date.now()}` } })}
            />
          ) : reasons.length ? (
            <Banner
              tone="info"
              message={`Sohbet kartında kullanılamaz: ${reasons.map((r) => INELIGIBLE[r]).join(" ")}`}
            />
          ) : null}

          {confirmDelete ? (
            <Surface style={{ gap: spacing.sm }}>
              <Text style={[type.body, { color: colors.ink }]}>Bu anı kalıcı olarak silinsin mi?</Text>
              <View style={styles.row}>
                <Button title="Vazgeç" variant="soft" onPress={() => setConfirmDelete(false)} style={{ flex: 1 }} />
                <Button
                  title="Sil"
                  variant="danger"
                  icon="trash-outline"
                  busy={busy}
                  onPress={remove}
                  style={{ flex: 1 }}
                />
              </View>
            </Surface>
          ) : (
            <Button title="Anıyı Sil" variant="plain" icon="trash-outline" onPress={() => setConfirmDelete(true)} />
          )}
        </>
      </Columns>
    </Screen>
  );
}

const styles = StyleSheet.create({
  badges: { flexDirection: "row", gap: spacing.sm, flexWrap: "wrap" },
  row: { flexDirection: "row", gap: spacing.sm },
});
