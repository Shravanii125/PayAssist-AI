
import { useState } from "react";

import Sidebar from "./components/Sidebar.jsx";
import ChatPanel from "./components/ChatPanel.jsx";
import AgentDecisionPanel from "./components/AgentDecisionPanel.jsx";
import TicketPanel from "./components/TicketPanel.jsx";

import { sendMessage } from "./api.js";

function createSessionId() {
  return `payassist-${Date.now()}-${Math.random()
    .toString(36)
    .slice(2, 9)}`;
}

function App() {
  const [sessionId, setSessionId] = useState(createSessionId);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Hello! Welcome to PayAssist AI. I'm your intelligent customer support assistant. How can I help you today?",
    },
  ]);

  const [lastResult, setLastResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSendMessage(message) {
    const cleanMessage = message.trim();

    if (!cleanMessage || loading) return;

    setError("");

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: cleanMessage,
      },
    ]);

    setLoading(true);

    try {
      const result = await sendMessage(cleanMessage, sessionId);

      setSessionId(result.session_id);
      setLastResult(result);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: result.response,
        },
      ]);
    } catch (err) {
      setError(
        err.message || "Unable to connect to PayAssist AI. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  function handleNewConversation() {
    setSessionId(createSessionId());
    setMessages([
      {
        role: "assistant",
        content:
          "Hello! Welcome to PayAssist AI. I'm your intelligent customer support assistant. How can I help you today?",
      },
    ]);
    setLastResult(null);
    setError("");
  }

  return (
    <div className="app-shell">
      <Sidebar onNewConversation={handleNewConversation} />

      <main className="main-workspace">
        <header className="topbar">
          <div>
            <p className="eyebrow">CUSTOMER SUPPORT WORKSPACE</p>
            <h1>AI Support Assistant</h1>
          </div>

          <div className="topbar-status">
            <span className="status-dot" />
            AI system online
          </div>
        </header>

        <div className="workspace-grid">
          <section className="chat-section">
            <ChatPanel
              messages={messages}
              onSendMessage={handleSendMessage}
              loading={loading}
              error={error}
            />
          </section>

          <aside className="insights-section">
            <AgentDecisionPanel result={lastResult} />
            <TicketPanel result={lastResult} />
          </aside>
        </div>
      </main>
    </div>
  );
}

export default App;
