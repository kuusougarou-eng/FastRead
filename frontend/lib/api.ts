import { getApiBaseUrl } from "./config";

export type DocumentSummary = {
  document_id: string;
  title: string | null;
  source_type: string;
  status: string;
  char_count: number;
  estimated_seconds: number | null;
  created_at: string;
  updated_at: string;
};

export type DocumentDetail = DocumentSummary & {
  rsvp_available: boolean;
};

export async function getAuthHeaders(): Promise<Record<string, string>> {
  return {
    "X-Clerk-User-Id": "dev_user_reading_shower",
    "X-User-Email": "dev@reading-shower.local"
  };
}

export async function apiFetch(path: string, init?: RequestInit): Promise<Response> {
  const headers = await getAuthHeaders();
  return fetch(`${getApiBaseUrl()}${path}`, {
    ...init,
    headers: {
      ...headers,
      ...init?.headers
    },
    cache: "no-store"
  });
}
