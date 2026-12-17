const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function responseError(response, fallback) {
  const body = await response.json().catch(() => null);
  const detail = body?.detail;
  const message =
    typeof detail === "string"
      ? detail
      : detail?.message || fallback;
  return new Error(message);
}

async function requestJson(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);
  if (!response.ok) {
    throw await responseError(response, `Request failed (${response.status})`);
  }
  if (response.status === 204) return null;
  return response.json();
}

function authHeaders(token, headers = {}) {
  return {
    ...headers,
    Authorization: `Bearer ${token}`,
  };
}

export async function register(email, password) {
  return requestJson("/api/auth/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
}

export async function login(email, password) {
  return requestJson("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
}

export async function loginWithGoogle(credential) {
  return requestJson("/api/auth/google", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ credential }),
  });
}

export async function fetchCurrentUser(token) {
  return requestJson("/api/auth/me", {
    headers: authHeaders(token),
  });
}

export async function logout(token) {
  return requestJson("/api/auth/logout", {
    method: "POST",
    headers: authHeaders(token),
  });
}

export async function fetchBusinesses(token) {
  const data = await requestJson("/api/eligibility/businesses", {
    headers: authHeaders(token),
  });
  return data.items;
}

export async function fetchCirculars(token) {
  return requestJson("/api/circulars", {
    headers: authHeaders(token),
  });
}

export async function uploadCircular(formData, token) {
  return requestJson("/api/circulars", {
    method: "POST",
    headers: authHeaders(token),
    body: formData,
  });
}

export async function supersedeCircular(payload, token) {
  return requestJson("/api/circulars/supersede", {
    method: "POST",
    headers: authHeaders(token, { "Content-Type": "application/json" }),
    body: JSON.stringify(payload),
  });
}

export async function streamEligibility(payload, handlers, token) {
  const response = await fetch(`${API_BASE}/api/eligibility/stream`, {
    method: "POST",
    headers: authHeaders(token, { "Content-Type": "application/json" }),
    body: JSON.stringify(payload),
  });

  if (!response.ok || !response.body) {
    throw await responseError(
      response,
      `Could not complete the eligibility assessment (${response.status}).`
    );
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const frames = buffer.split("\n\n");
    buffer = frames.pop() || "";

    for (const frame of frames) {
      const lines = frame.split("\n");
      let eventName = "message";
      let dataString = "";

      for (const line of lines) {
        if (line.startsWith("event:")) {
          eventName = line.slice(6).trim();
        } else if (line.startsWith("data:")) {
          dataString += line.slice(5).trim();
        }
      }

      if (!dataString) continue;
      const parsed = JSON.parse(dataString);

      if (eventName === "business_profile" && handlers.onProfile) {
        handlers.onProfile(parsed);
      } else if (eventName === "citations" && handlers.onCitations) {
        handlers.onCitations(parsed.items || []);
      } else if (eventName === "token" && handlers.onToken) {
        handlers.onToken(parsed.text || "");
      } else if (eventName === "done" && handlers.onDone) {
        handlers.onDone(parsed);
      } else if (eventName === "error" && handlers.onError) {
        handlers.onError(parsed.detail || "We couldn't complete this assessment.");
      }
    }
  }
}
