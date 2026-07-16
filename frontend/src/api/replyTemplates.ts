import { API_BASE } from "./leads";

export interface ReplyTemplate {
  id: number;
  name: string;
  body: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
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

export async function fetchReplyTemplates(): Promise<ReplyTemplate[]> {
  const response = await fetch(`${API_BASE}/reply-templates`, {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
  });

  return parseJsonResponse<ReplyTemplate[]>(response);
}

export async function createReplyTemplate(
  name: string,
  body: string,
): Promise<ReplyTemplate> {
  const response = await fetch(`${API_BASE}/reply-templates`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify({ name, body }),
  });

  return parseJsonResponse<ReplyTemplate>(response);
}

export async function updateReplyTemplate(
  id: number,
  name: string,
  body: string,
  isActive: boolean,
): Promise<ReplyTemplate> {
  const response = await fetch(`${API_BASE}/reply-templates/${id}`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify({ name, body, is_active: isActive }),
  });

  return parseJsonResponse<ReplyTemplate>(response);
}

export async function deleteReplyTemplate(id: number): Promise<void> {
  const response = await fetch(`${API_BASE}/reply-templates/${id}`, {
    method: "DELETE",
    headers: {
      Accept: "application/json",
    },
  });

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
}