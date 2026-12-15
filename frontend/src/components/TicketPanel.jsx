
import {
  Ticket,
  ShieldAlert,
  Tag,
  Flag,
  Users,
  FileText,
  Clock3,
  CheckCircle2,
  AlertTriangle,
  CalendarDays,
} from "lucide-react";

function formatLabel(value) {
  if (!value) return "Not specified";

  return value
    .replaceAll("_", " ")
    .replace(/\b\w/g, (character) => character.toUpperCase());
}

function formatDate(value) {
  if (!value) return "Not available";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Not available";
  }

  return date.toLocaleString();
}

function TicketPanel({ result }) {
  const ticket = result?.ticket;
  const escalation = result?.escalation;

  const record = ticket || escalation;
  const isEscalation = Boolean(escalation);

  const priority = record?.priority?.toLowerCase();

  return (
    <section className="insight-card ticket-card">
      <div className="insight-card-header">
        <div className="section-heading-icon">
          {isEscalation ? (
            <ShieldAlert size={19} />
          ) : (
            <Ticket size={19} />
          )}
        </div>

        <div>
          <h3>
            {isEscalation ? "Escalation details" : "Support ticket"}
          </h3>

          <p>Customer request information</p>
        </div>
      </div>

      {!record ? (
        <div className="ticket-empty">
          <div className="ticket-empty-icon">
            <FileText size={22} />
          </div>

          <h4>No active support record</h4>

          <p>
            When your request requires a ticket or urgent
            attention, the generated details will appear here.
          </p>
        </div>
      ) : (
        <div className="ticket-details">
          <div className="ticket-status-row">
            <span className="ticket-status">
              <CheckCircle2 size={13} />
              {isEscalation
                ? "Escalation prepared"
                : record.status || "Open"}
            </span>

            <span className="ticket-type">
              {isEscalation ? "ESCALATION" : "SUPPORT TICKET"}
            </span>
          </div>

          <div className="ticket-reference">
            <span>
              {isEscalation ? "RECORD TYPE" : "TICKET REFERENCE"}
            </span>

            <strong>
              {isEscalation
                ? "Priority escalation"
                : record.ticket_id || "Ticket ID pending"}
            </strong>
          </div>

          {!isEscalation && (
            <div className="ticket-info-item">
              <div className="ticket-info-label">
                <CalendarDays size={14} />
                Created on
              </div>

              <strong>{formatDate(record.created_at)}</strong>
            </div>
          )}

          <div className="ticket-info-grid">
            <div className="ticket-info-item">
              <div className="ticket-info-label">
                <Tag size={14} />
                Category
              </div>

              <strong>
                {formatLabel(
                  ticket?.category || escalation?.issue_type
                )}
              </strong>
            </div>

            <div className="ticket-info-item">
              <div className="ticket-info-label">
                <Flag size={14} />
                Priority
              </div>

              <strong className={`priority-value ${priority || ""}`}>
                {formatLabel(priority)}
              </strong>
            </div>
          </div>

          <div className="ticket-summary">
            <div className="ticket-info-label">
              <FileText size={14} />
              Issue summary
            </div>

            <p>{record.summary}</p>
          </div>

          <div className="ticket-assignment">
            <div className="ticket-info-label">
              {isEscalation ? (
                <AlertTriangle size={14} />
              ) : (
                <Users size={14} />
              )}

              {isEscalation
                ? "Recommended action"
                : "Suggested support team"}
            </div>

            <strong>
              {isEscalation
                ? escalation.recommended_action
                : ticket.suggested_owner}
            </strong>
          </div>

          <div className="ticket-note">
            <Clock3 size={15} />

            <p>
              {isEscalation
                ? "Escalation details prepared for the human support workflow."
                : "Your support ticket has been saved and can be retrieved using its ticket ID."}
            </p>
          </div>
        </div>
      )}
    </section>
  );
}

export default TicketPanel;
