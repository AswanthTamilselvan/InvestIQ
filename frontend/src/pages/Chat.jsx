
import { useEffect, useRef, useState } from "react";
import {
  Bot,
  Send,
  User,
  LoaderCircle,
  MessageSquare,
  Sparkles,
} from "lucide-react";

import { sendChatMessage } from "../services/chatService";

function Chat() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Hello! I'm InvestIQ AI. I can help you understand Indian stocks, financial ratios, company fundamentals and market research. What would you like to explore?",
    },
  ]);

  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [sessionId] = useState(
    () =>
      `web-${Date.now()}-${Math.random().toString(36).slice(2)}`
  );

  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  const handleSubmit = async (event) => {
    event.preventDefault();

    const userQuestion = question.trim();

    if (!userQuestion || loading) {
      return;
    }

    setQuestion("");
    setError("");
    setLoading(true);

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: userQuestion,
      },
    ]);

    try {
      const result = await sendChatMessage(
        userQuestion,
        sessionId
      );

      if (!result || !result.success || !result.response) {
        throw new Error(
          result?.message || "The AI returned an empty response."
        );
      }

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: result.response,
        },
      ]);
    } catch (err) {
      setError(
        err.response?.data?.message ||
          err.message ||
          "Unable to connect to InvestIQ AI."
      );
    } finally {
      setLoading(false);
    }
  };

  const suggestedQuestions = [
    "What is fundamental analysis?",
    "Explain the P/E ratio.",
    "How do I evaluate a company's financial health?",
  ];

  return (
    <div className="chat-page">
      <section className="chat-intro">
        <span className="eyebrow">
          <Sparkles size={15} />
          AI-POWERED FINANCIAL ASSISTANT
        </span>

        <h1>InvestIQ AI Chat</h1>

        <p>
          Ask questions about stocks, financial statements,
          company fundamentals and investment concepts.
        </p>
      </section>

      <section className="chat-container">
        <div className="chat-header">
          <div className="chat-header-icon">
            <Bot size={22} />
          </div>

          <div>
            <h2>InvestIQ Assistant</h2>
            <span>Financial research assistant</span>
          </div>

          <div className="chat-status">
            <span />
            AI Assistant
          </div>
        </div>

        <div className="chat-messages">
          {messages.map((message, index) => (
            <div
              key={index}
              className={`chat-message ${
                message.role === "user"
                  ? "user-message"
                  : "assistant-message"
              }`}
            >
              <div className="chat-avatar">
                {message.role === "user" ? (
                  <User size={17} />
                ) : (
                  <Bot size={17} />
                )}
              </div>

              <div className="chat-message-content">
                <span className="chat-sender">
                  {message.role === "user" ? "You" : "InvestIQ AI"}
                </span>

                <p>{message.content}</p>
              </div>
            </div>
          ))}

          {loading && (
            <div className="chat-message assistant-message">
              <div className="chat-avatar">
                <Bot size={17} />
              </div>

              <div className="chat-message-content">
                <span className="chat-sender">InvestIQ AI</span>

                <div className="chat-typing">
                  <LoaderCircle size={16} />
                  Analysing your question...
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {error && (
          <div className="chat-error">
            {error}
          </div>
        )}

        {messages.length === 1 && (
          <div className="chat-suggestions">
            <span>Try asking</span>

            {suggestedQuestions.map((item) => (
              <button
                key={item}
                type="button"
                disabled={loading}
                onClick={() => setQuestion(item)}
              >
                {item}
              </button>
            ))}
          </div>
        )}

        <form className="chat-input-form" onSubmit={handleSubmit}>
          <div className="chat-input-wrapper">
            <MessageSquare size={18} />

            <input
              type="text"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask InvestIQ anything about financial research..."
              disabled={loading}
            />

            <button
              type="submit"
              disabled={loading || !question.trim()}
              aria-label="Send message"
            >
              {loading ? (
                <LoaderCircle size={19} />
              ) : (
                <Send size={19} />
              )}
            </button>
          </div>

          <p className="chat-disclaimer">
            AI-generated information may be inaccurate.
            Verify important financial information independently.
            Not personalised investment advice.
          </p>
        </form>
      </section>
    </div>
  );
}

export default Chat;
