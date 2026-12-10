import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, TOKEN_KEY } from "../../api.js";

function AdminLayout({ children, onSignOut }) {
  const navigate = useNavigate();
  const [adminEmail, setAdminEmail] = useState("");
  const [authError, setAuthError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    api.currentAdmin({ signal: controller.signal })
      .then(({ email }) => {
        setAdminEmail(email);
      })
      .catch((error) => {
        if (!controller.signal.aborted) {
          setAuthError(error.message || "Unable to verify this admin session.");
        }
      });
    return () => controller.abort();
  }, []);

  function signOut() {
    window.sessionStorage.removeItem(TOKEN_KEY);
    onSignOut();
    navigate("/admin/login", { replace: true });
  }

  return (
    <div className="admin-shell">
      <aside className="admin-sidebar">
        <Link className="admin-sidebar-brand" to="/"><span className="admin-brand-wordmark">ORCHID</span><span>STUDIO ADMIN</span></Link>
        <div className="admin-sidebar-label">WORKSPACE</div>
        <nav aria-label="Admin navigation" className="admin-nav">
          <a aria-current="page" className="admin-nav-link" href="/admin"><span className="admin-nav-icon">▦</span> Overview & catalogue</a>
        </nav>
        <div className="admin-sidebar-bottom">
          <div className="admin-sidebar-note"><span className="admin-status-dot" /><span>Catalogue manager<small>Your changes save to the live shop</small></span></div>
          <button className="admin-signout-button" onClick={signOut} type="button"><span aria-hidden="true">↗</span> Sign out</button>
        </div>
      </aside>
      <main className="admin-main">
        <header className="admin-topbar">
          <div><span className="admin-topbar-caption">ORCHID STUDIO</span><span className="admin-topbar-divider">/</span><span>Catalogue</span></div>
          <div className="admin-user"><span className="admin-user-avatar">{adminEmail ? adminEmail[0].toUpperCase() : "A"}</span><span>{adminEmail || "Admin account"}</span></div>
        </header>
        {authError ? <div className="admin-content"><p className="admin-alert" role="alert">{authError}</p></div> : children}
      </main>
    </div>
  );
}

export default AdminLayout;