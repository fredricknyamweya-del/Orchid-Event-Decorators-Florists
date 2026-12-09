import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, TOKEN_KEY } from "../../api.js";

function AdminLayout({ children }) {
  const [adminEmail, setAdminEmail] = useState("");
  const [authError, setAuthError] = useState("");

  useEffect(() => {
    let active = true;
    api.currentAdmin()
      .then(({ email }) => {
        if (active) setAdminEmail(email);
      })
      .catch((error) => {
        if (active) setAuthError(error.message);
      });
    return () => {
      active = false;
    };
  }, []);

  function signOut() {
    window.sessionStorage.removeItem(TOKEN_KEY);
    window.location.assign("/admin/login");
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