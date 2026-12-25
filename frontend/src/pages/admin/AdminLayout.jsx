import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { api } from "../../api.js";

function AdminLayout({ children, onSignOut }) {
  const navigate = useNavigate();
  const { pathname } = useLocation();
  const [adminEmail, setAdminEmail] = useState("");
  const [accountMenuOpen, setAccountMenuOpen] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    api.currentAdmin({ signal: controller.signal })
      .then(({ email }) => {
        setAdminEmail(email);
      })
      .catch((error) => {
        if (controller.signal.aborted || error?.status === 401) return;
        onSignOut();
        navigate("/admin/login", {
          replace: true,
          state: { message: "Unable to verify your session. Please sign in again." },
        });
      });
    return () => controller.abort();
  }, [navigate, onSignOut]);

  useEffect(() => {
    if (!accountMenuOpen) return undefined;
    function closeOnEscape(event) {
      if (event.key === "Escape") setAccountMenuOpen(false);
    }
    window.addEventListener("keydown", closeOnEscape);
    return () => window.removeEventListener("keydown", closeOnEscape);
  }, [accountMenuOpen]);

  async function signOut() {
    setAccountMenuOpen(false);
    try {
      await api.logout();
    } catch {
      // Local sign-out still completes if the server is unreachable.
    }
    onSignOut();
    navigate("/admin/login", { replace: true });
  }

  return (
    <div className="admin-shell">
      <aside className="admin-sidebar">
        <Link className="admin-sidebar-brand" to="/"><span className="admin-brand-wordmark">ORCHID</span><span>STUDIO ADMIN</span></Link>
        <div className="admin-sidebar-label">WORKSPACE</div>
        <nav aria-label="Admin navigation" className="admin-nav">
          <Link aria-current={pathname === "/admin" ? "page" : undefined} className="admin-nav-link" to="/admin"><span aria-hidden="true" className="admin-nav-icon">▦</span> Catalogue</Link>
          <Link aria-current={pathname.startsWith("/admin/reviews") ? "page" : undefined} className="admin-nav-link" to="/admin/reviews"><span aria-hidden="true" className="admin-nav-icon">★</span> Reviews</Link>
          <Link aria-current={pathname.startsWith("/admin/requests") ? "page" : undefined} className="admin-nav-link" to="/admin/requests"><span aria-hidden="true" className="admin-nav-icon">≡</span> Requests</Link>
        </nav>
        <div className="admin-sidebar-bottom">
          <div className="admin-sidebar-note"><span className="admin-status-dot" /><span>Catalogue manager<small>Your changes save to the live shop</small></span></div>
          <button className="admin-signout-button" onClick={signOut} type="button"><span aria-hidden="true">↗</span> Sign out</button>
        </div>
      </aside>
      <main className="admin-main">
        <header className="admin-topbar">
          <div><span className="admin-topbar-caption">ORCHID STUDIO</span><span className="admin-topbar-divider">/</span><span>{pathname.startsWith("/admin/reviews") ? "Reviews" : pathname.startsWith("/admin/requests") ? "Requests" : "Catalogue"}</span></div>
          <button aria-controls="admin-account-drawer" aria-expanded={accountMenuOpen} className="admin-user" onClick={() => setAccountMenuOpen((isOpen) => !isOpen)} type="button">
            <span className="admin-user-avatar">{adminEmail ? adminEmail[0].toUpperCase() : "A"}</span><span>{adminEmail || "Admin account"}</span>
          </button>
        </header>
        {children}
        {accountMenuOpen && (
          <>
            <button aria-label="Close account menu" className="admin-drawer-backdrop" onClick={() => setAccountMenuOpen(false)} type="button" />
            <aside aria-label="Account navigation" className="admin-account-drawer" id="admin-account-drawer">
              <div className="admin-drawer-heading">
                <div><span className="admin-topbar-caption">ACCOUNT</span><strong>{adminEmail || "Admin account"}</strong></div>
                <button aria-label="Close account menu" className="admin-drawer-close" onClick={() => setAccountMenuOpen(false)} type="button">×</button>
              </div>
              <nav aria-label="Account navigation links" className="admin-drawer-nav">
                <Link onClick={() => setAccountMenuOpen(false)} to="/admin">Catalogue</Link>
                <Link onClick={() => setAccountMenuOpen(false)} to="/admin/reviews">Reviews</Link>
                <Link onClick={() => setAccountMenuOpen(false)} to="/admin/requests">Requests</Link>
              </nav>
              <button className="admin-signout-button" onClick={signOut} type="button"><span aria-hidden="true">↗</span> Sign out</button>
            </aside>
          </>
        )}
      </main>
    </div>
  );
}

export default AdminLayout;