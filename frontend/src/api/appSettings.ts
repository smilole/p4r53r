import { API_BASE } from "./leads";

export interface AppSettings {
  auto_reply_enabled: boolean;
}

async function parseJsonResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let errorMessage = `Request failed with status ${response.status}`;

    try {
      const payload = (await response.json()) as { detail?: string };

      if (typeof payload.detail === "string" && payload.detail.trim()) {
        errorMessage = payload.detail;
      }
    } catch {
      // Ignore JSON parsing errors and keep the fallback message.
    }

    throw new Error(errorMessage);
  }

  return (await response.json()) as T;
}

export async function fetchAppSettings(): Promise<AppSettings> {
  const response = await fetch(`${API_BASE}/settings`, {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
  });

  return parseJsonResponse<AppSettings>(response);
}

export async function updateAppSettings(autoReplyEnabled: boolean): Promise<AppSettings> {
  const response = await fetch(`${API_BASE}/settings`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify({ auto_reply_enabled: autoReplyEnabled }),
  });

  return parseJsonResponse<AppSettings>(response);
}