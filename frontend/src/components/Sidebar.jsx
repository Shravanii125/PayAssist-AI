
import {
  LayoutDashboard,
  MessageSquare,
  Plus,
  History,
  Settings,
  CircleHelp,
  ShieldCheck,
  Sparkles,
  ChevronRight,
  CreditCard,
} from "lucide-react";

function Sidebar({ onNewConversation }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">
          <CreditCard size={22} />
          <span className="brand-sparkle">
            <Sparkles size={11} />
          </span>
        </div>

        <div>
          <h2>PayAssist<span>AI</span></h2>
          <p>SMART SUPPORT PLATFORM</p>
        </div>
      </div>

      <div className="sidebar-content">
        <p className="sidebar-label">WORKSPACE</p>

        <nav className="sidebar-nav">
          <button className="nav-item active" type="button">
            <LayoutDashboard size={18} />
            <span>Dashboard</span>
          </button>

          <button
            className="nav-item"
            type="button"
            onClick={onNewConversation}
          >
            <MessageSquare size={18} />
            <span>AI Assistant</span>
            <ChevronRight size={15} className="nav-chevron" />
          </button>
        </nav>

        <button
          className="new-chat-button"
          type="button"
          onClick={onNewConversation}
        >
          <Plus size={18} />
          <span>New conversation</span>
        </button>

        <div className="sidebar-history">
          <div className="history-heading">
            <p className="sidebar-label">RECENT ACTIVITY</p>
            <History size={15} />
          </div>

          <div className="history-empty">
            <MessageSquare size={19} />
            <p>Your recent conversations will appear here.</p>
          </div>
        </div>

        <div className="sidebar-bottom">
          <div className="security-card">
            <div className="security-icon">
              <ShieldCheck size={18} />
            </div>

            <div>
              <strong>Secure support</strong>
              <p>Your conversations are protected.</p>
            </div>
          </div>

          <nav className="sidebar-nav secondary-nav">
            <button className="nav-item" type="button">
              <Settings size={18} />
              <span>Settings</span>
            </button>

            <button className="nav-item" type="button">
              <CircleHelp size={18} />
              <span>Help & support</span>
            </button>
          </nav>

          <div className="profile">
            <div className="profile-avatar">PA</div>

            <div className="profile-details">
              <strong>PayAssist User</strong>
              <span>Customer account</span>
            </div>

            <span className="profile-status" />
          </div>
        </div>
      </div>
    </aside>
  );
}

export default Sidebar;
