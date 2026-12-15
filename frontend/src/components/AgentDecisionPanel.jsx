
import {
  BrainCircuit,
  BookOpen,
  Ticket,
  ShieldAlert,
  MessageCircle,
  CheckCircle2,
  Activity,
  ChevronRight,
  Sparkles,
} from "lucide-react";

const agentDetails = {
  kb: {
    name: "Knowledge Base Agent",
    description: "Retrieved information from the FAQ knowledge base.",
    icon: BookOpen,
    color: "blue",
  },
  ticket: {
    name: "Ticket Agent",
    description: "Prepared a structured customer support ticket.",
    icon: Ticket,
    color: "orange",
  },
  escalation: {
    name: "Escalation Agent",
    description: "Prepared an urgent issue for human support.",
    icon: ShieldAlert,
    color: "red",
  },
  chitchat: {
    name: "Chitchat Agent",
    description: "Handled a general conversation.",
    icon: MessageCircle,
    color: "purple",
  },
};

function AgentDecisionPanel({ result }) {
  const route = result?.route;
  const agent = route ? agentDetails[route] : null;

  const AgentIcon = agent?.icon;

  return (
    <section className="insight-card agent-card">
      <div className="insight-card-header">
        <div className="section-heading-icon">
          <BrainCircuit size={19} />
        </div>

        <div>
          <h3>Agent intelligence</h3>
          <p>Supervisor decision overview</p>
        </div>

        <span className="live-indicator">
          <span />
          LIVE
        </span>
      </div>

      {!result ? (
        <div className="empty-insight">
          <div className="empty-insight-icon">
            <Sparkles size={23} />
          </div>

          <h4>Waiting for your query</h4>

          <p>
            The AI supervisor will analyse your message and
            select the most suitable specialist agent.
          </p>

          <div className="agent-flow-preview">
            <div className="flow-node supervisor-node">
              <BrainCircuit size={15} />
              <span>Supervisor</span>
            </div>

            <ChevronRight size={15} />

            <div className="flow-node specialist-node">
              <Activity size={15} />
              <span>Specialist agent</span>
            </div>
          </div>
        </div>
      ) : (
        <div className="agent-result">
          <p className="result-label">SELECTED SPECIALIST</p>

          {agent ? (
            <div className={`selected-agent ${agent.color}`}>
              <div className="selected-agent-icon">
                <AgentIcon size={21} />
              </div>

              <div className="selected-agent-details">
                <h4>{agent.name}</h4>
                <p>{agent.description}</p>
              </div>

              <CheckCircle2 size={19} className="agent-check" />
            </div>
          ) : (
            <div className="selected-agent">
              <div className="selected-agent-details">
                <h4>{route || "Unknown agent"}</h4>
              </div>
            </div>
          )}

          <div className="decision-reason">
            <div className="reason-heading">
              <BrainCircuit size={15} />
              <span>Supervisor reasoning</span>
            </div>

            <p>
              {result.reasoning ||
                "The supervisor selected this specialist based on your request."}
            </p>
          </div>

          {result.kb_sources?.length > 0 && (
            <div className="knowledge-sources">
              <div className="sources-heading">
                <BookOpen size={15} />
                <span>Knowledge sources</span>
                <span className="source-count">
                  {result.kb_sources.length}
                </span>
              </div>

              {result.kb_sources.map((source) => (
                <div
                  className="source-item"
                  key={source.id}
                >
                  <div className="source-icon">
                    <BookOpen size={14} />
                  </div>

                  <div className="source-details">
                    <p>{source.question}</p>
                    <span>
                      {source.category?.replaceAll("_", " ")}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}

          <div className="decision-footer">
            <CheckCircle2 size={15} />
            <span>Agent execution completed</span>
          </div>
        </div>
      )}
    </section>
  );
}

export default AgentDecisionPanel;
