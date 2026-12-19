import { Platform } from "react-native";
import type {
  Card,
  CardRequest,
  Label,
  Memory,
  MemoryCreate,
  MemoryEligibility,
  MemoryUpdate,
  Photo,
  Prediction,
  Profile,
  ProfileCreate,
} from "./types";

/**
 * Backend address. Set EXPO_PUBLIC_API_URL in app/.env when the API is not on this machine,
 * for example http://192.168.1.20:8000 when testing on an iPhone with Expo Go.
 * The exported web build (`npm run build:web`) is served by the backend itself, so there the
 * API is on the page's own address.
 */
function defaultApiUrl(): string {
  if (Platform.OS === "web" && !__DEV__ && typeof window !== "undefined") return window.location.origin;
  return "http://localhost:8000";
}

export const API_URL = (process.env.EXPO_PUBLIC_API_URL || defaultApiUrl()).replace(/\/+$/, "");

/** Full address of a stored photo, for <Image source={{ uri }} />. */
export const photoUri = (photo: Photo) => `${API_URL}${photo.url}`;

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
    public readonly detail?: unknown,
  ) {
    super(message);
  }
}

function messageFor(status: number, detail: unknown): string {
  if (status === 0) return "Sunucuya ulaşılamadı. Sunucunun çalıştığından emin olun.";
  if (status === 404 && typeof detail === "string" && detail.startsWith("No eligible")) {
    return "Sohbet kartı için onaylı bir anı yok. Önce bir anıyı onaylayın.";
  }
  if (status === 404) return "Aradığınız kayıt bulunamadı.";
  if (status === 409 && typeof detail === "string" && detail.includes("photos")) {
    return "Bir anıya en fazla 6 fotoğraf eklenebilir.";
  }
  if (status === 413 || (status === 422 && typeof detail === "string" && detail.startsWith("Photo is larger"))) {
    return "Fotoğraf çok büyük. Daha küçük bir fotoğraf seçin.";
  }
  if (status === 422 && typeof detail === "string" && detail.startsWith("Only JPEG")) {
    return "Bu dosya bir fotoğraf olarak okunamadı. JPEG ya da PNG seçin.";
  }
  if (status === 422) return "Bilgiler kaydedilemedi. Alanları kontrol edin.";
  return "Bir sorun oluştu. Lütfen tekrar deneyin.";
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", Accept: "application/json", ...init?.headers },
    });
  } catch {
    throw new ApiError(0, messageFor(0, undefined));
  }
  if (response.status === 204) return undefined as T;
  const body = await response.json().catch(() => undefined);
  if (!response.ok) {
    const detail = body && typeof body === "object" && "detail" in body ? body.detail : body;
    throw new ApiError(response.status, messageFor(response.status, detail), detail);
  }
  return body as T;
}

const json = (method: string, body: unknown): RequestInit => ({ method, body: JSON.stringify(body) });

function query(params: Record<string, string | undefined>): string {
  const entries = Object.entries(params).filter((entry): entry is [string, string] => entry[1] !== undefined);
  return entries.length ? `?${new URLSearchParams(entries).toString()}` : "";
}

export const api = {
  classify: (memory_text: string) => request<Prediction>("/classify", json("POST", { memory_text })),

  listProfiles: () => request<Profile[]>("/profiles"),
  getProfile: (id: number) => request<Profile>(`/profiles/${id}`),
  createProfile: (body: ProfileCreate) => request<Profile>("/profiles", json("POST", body)),
  updateProfile: (id: number, body: Partial<ProfileCreate>) => request<Profile>(`/profiles/${id}`, json("PATCH", body)),

  listMemories: (profileId: number, filters: { category?: Label; approval_status?: string } = {}) =>
    request<Memory[]>(`/profiles/${profileId}/memories${query(filters)}`),
  getMemory: (id: number) => request<Memory>(`/memories/${id}`),
  createMemory: (profileId: number, body: MemoryCreate) =>
    request<Memory>(`/profiles/${profileId}/memories`, json("POST", body)),
  updateMemory: (id: number, body: MemoryUpdate) => request<Memory>(`/memories/${id}`, json("PATCH", body)),
  deleteMemory: (id: number) => request<void>(`/memories/${id}`, { method: "DELETE" }),
  addPhoto: (memoryId: number, image_base64: string, caption?: string) =>
    request<Photo>(`/memories/${memoryId}/photos`, json("POST", { image_base64, ...(caption ? { caption } : {}) })),
  deletePhoto: (photoId: number) => request<void>(`/photos/${photoId}`, { method: "DELETE" }),

  memoryEligibility: (id: number) => request<MemoryEligibility>(`/memories/${id}/eligibility`),

  createCard: (profileId: number, body: CardRequest = {}) =>
    request<Card>(`/profiles/${profileId}/cards`, json("POST", body)),
};
