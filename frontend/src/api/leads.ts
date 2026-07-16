export const API_BASE = import.meta.env.VITE_API_BASE_URL;

export type LeadStatus = "NEW" | "IN_PROGRESS" | "ANSWERED" | "CLOSED";

export interface TelegramChatRead {
  id: number;
  title: string;
  username: string | null;
  chat_type: string;
}

export interface TelegramMessageRead {
  id: number;
  text: string;
  sender_username: string | null;
  sender_first_name: string | null;
  sender_last_name: string | null;
  message_date: string;
  is_comment: boolean;
  chat: TelegramChatRead;
}

export interface Lead {
  id: number;
  status: LeadStatus;
  score: number;
  category: string | null;
  matched_keywords: string[];
  created_at: string;
  updated_at: string;
  telegram_message: TelegramMessageRead;
}

export interface Reply {
  id: number;
  lead_id: number;
  text: string;
  sent_at: string;
  created_at: string;
}

interface LeadCreatedEvent {
  event: "lead_created";
  data: Lead;
}

interface UnknownSocketEvent {
  event?: string;
  data?: unknown;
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

export async function fetchLeads(status?: string): Promise<Lead[]> {
  const url = new URL(`${API_BASE}/leads`);

  if (status) {
    url.searchParams.set("lead_status", status);
  }

  const response = await fetch(url.toString(), {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
  });

  return parseJsonResponse<Lead[]>(response);
}

export async function updateLeadStatus(id: number, status: string): Promise<Lead> {
  const response = await fetch(`${API_BASE}/leads/${id}/status`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify({ status }),
  });

  return parseJsonResponse<Lead>(response);
}

export async function fetchReplies(leadId: number): Promise<Reply[]> {
  const response = await fetch(`${API_BASE}/leads/${leadId}/replies`, {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
  });

  return parseJsonResponse<Reply[]>(response);
}

export async function generateReplyVariants(leadId: number): Promise<string[]> {
  const response = await fetch(`${API_BASE}/leads/${leadId}/generate-replies`, {
    method: "POST",
    headers: {
      Accept: "application/json",
    },
  });

  return parseJsonResponse<string[]>(response);
}

export async function sendReply(leadId: number, text: string): Promise<Reply> {
  const response = await fetch(`${API_BASE}/leads/${leadId}/replies`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify({ text }),
  });

  return parseJsonResponse<Reply>(response);
}

export async function deleteLead(id: number): Promise<void> {
  const response = await fetch(`${API_BASE}/leads/${id}`, {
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

function toWebSocketBaseUrl(apiBase: string): string {
  if (apiBase.startsWith("https://")) {
    return apiBase.replace(/^https:\/\//, "wss://");
  }

  if (apiBase.startsWith("http://")) {
    return apiBase.replace(/^http:\/\//, "ws://");
  }

  return apiBase;
}

export function createLeadsSocket(onMessage: (lead: Lead) => void): WebSocket {
  const socket = new WebSocket(`${toWebSocketBaseUrl(API_BASE)}/ws/leads`);

  socket.addEventListener("message", (event) => {
    let payload: UnknownSocketEvent;

    try {
      payload = JSON.parse(event.data) as UnknownSocketEvent;
    } catch {
      return;
    }

    if (payload.event !== "lead_created" || !payload.data) {
      return;
    }

    onMessage((payload as LeadCreatedEvent).data);
  });

  return socket;
}
