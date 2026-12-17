import * as ImagePicker from "expo-image-picker";

export interface PickedPhoto {
  /** Shown as a preview before the upload finishes. */
  uri: string;
  /** Sent to the API: base64 JPEG data, or a data: URL on the web. */
  data: string;
}

/**
 * Opens the photo library and returns one photo, or null if the caregiver cancels.
 * Compression keeps the upload small; the backend accepts up to 6 MB.
 */
export async function pickPhoto(): Promise<PickedPhoto | null> {
  const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
  if (!permission.granted && permission.accessPrivileges !== "limited") {
    throw new Error("Fotoğraflara erişim izni verilmedi. Telefon ayarlarından izin verebilirsiniz.");
  }
  const result = await ImagePicker.launchImageLibraryAsync({
    mediaTypes: "images",
    quality: 0.6,
    base64: true,
    allowsEditing: true,
    exif: false,
  });
  const asset = result.canceled ? undefined : result.assets[0];
  if (!asset) return null;
  const data = asset.base64 ?? (asset.uri.startsWith("data:") ? asset.uri : null);
  if (!data) throw new Error("Fotoğraf okunamadı. Başka bir fotoğraf deneyin.");
  return { uri: asset.uri, data };
}
