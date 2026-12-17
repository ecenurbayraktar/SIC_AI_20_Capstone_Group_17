/** Shapes returned by the FastAPI backend (see backend/schemas.py). */
export type Label = "FAMILY" | "CAREER" | "HOBBY" | "TRAVEL" | "FOOD" | "OTHER";
export type ApprovalStatus = "pending" | "approved" | "rejected";

export interface Prediction {
  labels: Label[];
  scores: Record<string, number>;
  needs_review: boolean;
}

export interface Profile {
  id: number;
  display_name: string;
  form_of_address: string;
  interests: string[];
  excluded_topics: string[];
  memory_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProfileCreate {
  display_name: string;
  form_of_address: string;
  interests?: string[];
  excluded_topics?: string[];
}

export interface Photo {
  id: number;
  memory_id: number;
  /** Path on the API, e.g. "/photos/3"; use photoUri() to get a full address. */
  url: string;
  content_type: string;
  caption: string | null;
  created_at: string;
}

export interface Memory {
  id: number;
  profile_id: number;
  memory_text: string;
  labels: Label[];
  label_source: "model" | "caregiver";
  suggestion: Prediction;
  approval_status: ApprovalStatus;
  sensitive: boolean;
  source_id: string | null;
  is_synthetic: boolean;
  photos: Photo[];
  created_at: string;
  updated_at: string;
}

export interface MemoryCreate {
  memory_text: string;
  sensitive?: boolean;
  labels?: Label[];
  approval_status?: ApprovalStatus;
}

export interface MemoryUpdate {
  memory_text?: string;
  labels?: Label[];
  approval_status?: ApprovalStatus;
  sensitive?: boolean;
}

export type IneligibleReason = "not_approved" | "sensitive" | "excluded_topic" | "category_mismatch";

export interface MemoryEligibility {
  memory_id: number;
  eligible: boolean;
  reasons: IneligibleReason[];
}

export interface Card {
  profile_id: number;
  category: Label;
  opener: string;
  question: string;
  choices: string[];
  source_ids: number[];
  sources: Memory[];
  origin: "gemini" | "template";
  needs_review: boolean;
  flags: string[];
  draft_rejections: string[];
}

export interface CardRequest {
  category?: Label;
  memory_ids?: number[];
}
