import { getApiBaseUrl } from "./config";

async function getClerkToken(): Promise<string | null> {
  const clerk = (window as unknown as { Clerk?: { session?: { getToken: () => Promise<string | null> } } }).Clerk;
  return clerk?.session?.getToken() ?? null;
}

export async function clientApiFetch(path: string, init?: RequestInit): Promise<Response> {
  const token = await getClerkToken();
  return fetch(`${getApiBaseUrl()}${path}`, {
    ...init,
    headers: {
      ...(token
        ? { Authorization: `Bearer ${token}` }
        : {
            "X-Clerk-User-Id": "dev_user_reading_shower",
            "X-User-Email": "dev@reading-shower.local"
          }),
      ...init?.headers
    }
  });
}
