
import { useEffect, useRef, useState } from "react";

import {
  Bot,
  Send,
  Paperclip,
  Sparkles,
  UserRound,
  CreditCard,
  ArrowUpRight,
  RotateCcw,
  ShieldCheck,
} from "lucide-react";

import ReactMarkdown from "react-markdown";

const suggestions = [
  {
    icon: CreditCard,
    label: "Payment issue",
    message: "My payment was deducted but the transaction failed.",
  },
  {
    icon: ShieldCheck,
    label: "KYC assistance",
    message: "How can I complete my KYC verification?",
  },
  {
    icon: RotateCcw,
    label: "Refund status",
    message: "How can I check the status of my refund?",
  },
];

function ChatPanel({ messages, onSendMessage, loading, error }) {
  const [input, setInput] = useState("");
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "end",
    });
  }, [messages, loading]);

  function handleSubmit(event) {
    event.preventDefault();

    const message = input.trim();

    if (!message || loading) return;

    onSendMessage(message);
    setInput("");
  }

  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSubmit(event);
    }
  }

  function handleSuggestion(message) {
    if (loading) return;

    onSendMessage(message);
    setInput("");
  }

  const hasConversation = messages.length > 1;

  return (
    <div className="chat-panel">
      <div className="chat-header">
        <div className="assistant-identity">
          <div className="assistant-avatar">
            <Bot size={22} />
            <span className="avatar-online" />
          </div>

          <div>
            <h2>PayAssist AI</h2>
            <p>
              <span className="online-dot" />
              Your intelligent support assistant
            </p>
          </div>
        </div>

        <div className="chat-header-badge">
          <ShieldCheck size={14} />
          Secure session
        </div>
      </div>

      <div className="chat-messages">
        {!hasConversation && (
          <div className="welcome-section">
            <div className="welcome-icon">
              <Sparkles size={25} />
            </div>

            <p className="welcome-eyebrow">YOUR PERSONAL AI ASSISTANT</p>

            <h2>
              How can we help
              <br />
              you today?
            </h2>

            <p className="welcome-description">
              Get intelligent assistance with payments, refunds,
              account verification and more. Our AI agents are
              ready to help.
            </p>

            <div className="suggestion-grid">
              {suggestions.map((suggestion) => {
                const Icon = suggestion.icon;

                return (
                  <button
                    key={suggestion.label}
                    className="suggestion-card"
                    type="button"
                    disabled={loading}
                    onClick={() =>
                      handleSuggestion(suggestion.message)
                    }
                  >
                    <span className="suggestion-icon">
                      <Icon size={18} />
                    </span>

                    <span className="suggestion-text">
                      {suggestion.label}
                    </span>

                    <ArrowUpRight
                      size={15}
                      className="suggestion-arrow"
                    />
                  </button>
                );
              })}
            </div>
          </div>
        )}

        <div className="message-list">
          {messages.map((message, index) => (
            <div
              key={`${message.role}-${index}`}
              className={`message-row ${
                message.role === "user"
                  ? "user-message-row"
                  : "assistant-message-row"
              }`}
            >
              <div className="message-avatar">
                {message.role === "user" ? (
                  <UserRound size={17} />
                ) : (
                  <Bot size={17} />
                )}
              </div>

              <div className="message-content">
                <div className="message-author">
                  {message.role === "user"
                    ? "You"
                    : "PayAssist AI"}
                </div>

                <div className="message-bubble">
                  {message.role === "assistant" ? (
                    <ReactMarkdown>
                      {message.content}
                    </ReactMarkdown>
                  ) : (
                    <p>{message.content}</p>
                  )}
                </div>
              </div>
            </div>
          ))}

          {loading && (
            <div className="message-row assistant-message-row">
              <div className="message-avatar">
                <Bot size={17} />
              </div>

              <div className="message-content">
                <div className="message-author">PayAssist AI</div>

                <div className="message-bubble typing-bubble">
                  <span className="typing-dot" />
                  <span className="typing-dot" />
                  <span className="typing-dot" />
                  <span className="typing-label">
                    AI agents are thinking...
                  </span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {error && (
        <div className="chat-error" role="alert">
          {error}
        </div>
      )}

      <div className="chat-composer-area">
        <form className="chat-composer" onSubmit={handleSubmit}>
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask anything about your payments..."
            rows={1}
            maxLength={4000}
            disabled={loading}
          />

          <div className="composer-actions">
            <div className="composer-hint">
              <Paperclip size={15} />
              <span>AI-powered customer support</span>
            </div>

            <button
              className="send-button"
              type="submit"
              disabled={!input.trim() || loading}
              aria-label="Send message"
            >
              <Send size={17} />
            </button>
          </div>
        </form>

        <p className="composer-disclaimer">
          PayAssist AI can make mistakes. Never share your OTP,
          password or PIN.
        </p>
      </div>
    </div>
  );
}

export default ChatPanel;
