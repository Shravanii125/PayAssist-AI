
const API_BASE_URL = "http://127.0.0.1:8000";

/**
 * Send a customer message to the PayAssist AI backend.
 */
export async function sendMessage(message, sessionId = null) {
  try {
    const response = await fetch(`${API_BASE_URL}/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify({
        message,
        session_id: sessionId,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || `Request failed with status ${response.status}`
      );
    }

    return data;
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error(
        "Cannot connect to PayAssist AI. Please check whether the backend server is running."
      );
    }

    throw error;
  }
}

/**
 * Retrieve the messages belonging to a conversation.
 */
export async function getConversationHistory(sessionId) {
  if (!sessionId) {
    throw new Error("A valid session ID is required.");
  }

  try {
    const response = await fetch(
      `${API_BASE_URL}/history/${encodeURIComponent(sessionId)}`,
      {
        method: "GET",
        headers: {
          Accept: "application/json",
        },
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || `Request failed with status ${response.status}`
      );
    }

    return data;
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error(
        "Unable to retrieve conversation history. Check the backend connection."
      );
    }

    throw error;
  }
}

/**
 * Check whether the backend is available.
 */
export async function checkBackendHealth() {
  const response = await fetch(`${API_BASE_URL}/health`);

  if (!response.ok) {
    throw new Error("PayAssist AI backend is unavailable.");
  }

  return response.json();
}
