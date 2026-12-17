import { router, useLocalSearchParams } from "expo-router";
import React, { useState } from "react";
import { Text } from "react-native";
import { api } from "../../api/client";
import { Banner, Button, Field, Header, Screen, Surface } from "../../components/ui";
import { useProfiles } from "../../lib/ProfileContext";
import { colors, spacing, type } from "../../theme";

const splitTerms = (text: string) =>
  text
    .split(",")
    .map((t) => t.trim())
    .filter(Boolean);

/** Creates a profile, or edits one when an id is given. */
export default function EditProfileScreen() {
  const { id } = useLocalSearchParams<{ id?: string }>();
  const { profiles, refresh, select } = useProfiles();
  const existing = id ? profiles.find((p) => p.id === Number(id)) : undefined;

  const [name, setName] = useState(existing?.display_name ?? "");
  const [address, setAddress] = useState(existing?.form_of_address ?? "");
  const [interests, setInterests] = useState(existing?.interests.join(", ") ?? "");
  const [excluded, setExcluded] = useState(existing?.excluded_topics.join(", ") ?? "");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function save() {
    setBusy(true);
    setError(null);
    const body = {
      display_name: name.trim(),
      form_of_address: address.trim(),
      interests: splitTerms(interests),
      excluded_topics: splitTerms(excluded),
    };
    try {
      const saved = existing ? await api.updateProfile(existing.id, body) : await api.createProfile(body);
      await refresh();
      select(saved.id);
      router.back();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
      setBusy(false);
    }
  }

  return (
    <Screen edges={["top", "bottom"]}>
      <Header title={existing ? "Profili Düzenle" : "Yeni Profil"} back />
      <Text style={[type.body, { color: colors.muted }]}>
        Sohbet kartları bu kişiye seçtiğiniz hitapla seslenir ve kaçınılacak konuları hiç kullanmaz.
      </Text>
      <Surface style={{ gap: spacing.md }}>
        <Field label="Adı" required value={name} onChangeText={setName} placeholder="Emine Yılmaz" maxLength={100} />
        <Field
          label="Nasıl hitap ediyorsunuz?"
          required
          value={address}
          onChangeText={setAddress}
          placeholder="Anne, Emine Hanım, Babaanne…"
          maxLength={100}
        />
        <Field
          label="İlgi alanları"
          value={interests}
          onChangeText={setInterests}
          placeholder="bahçe, yemek, Zeki Müren şarkıları"
          hint="Virgülle ayırın."
        />
        <Field
          label="Kaçınılacak konular"
          value={excluded}
          onChangeText={setExcluded}
          placeholder="hastane, deprem"
          hint="Virgülle ayırın. Bu kelimeleri içeren anılar sohbet kartlarında kullanılmaz."
        />
      </Surface>
      {error ? <Banner message={error} /> : null}
      <Button title="Kaydet" icon="checkmark" large disabled={!name.trim() || !address.trim()} busy={busy} onPress={save} />
    </Screen>
  );
}
