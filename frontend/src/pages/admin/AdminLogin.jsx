import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { api, DEMO_AUTH_ENABLED } from "../../api.js";

function AdminLogin({ onSignedIn }) {
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState(location.state?.message || "");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    const normalizedEmail = email.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(normalizedEmail)) {
      setError("Enter a valid email address.");
      return;
    }
    if (!password.trim()) {
      setError("Enter your password.");
      return;
    }
    setIsSubmitting(true);
    try {
      await api.login(normalizedEmail, password);
      onSignedIn(true);
      navigate("/admin", { replace: true });
    } catch (loginError) {
      setError(loginError.message || "Unable to sign in. Please try again.");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="admin-login-page">
      <div className="admin-login-art" aria-hidden="true">
        <span className="admin-login-art-label">ORCHID · NAIROBI</span>
        <p>Thoughtful flowers<br />for every occasion.</p>
        <span className="admin-login-art-caption">THE FLOWER STUDIO · EST. 2018</span>
      </div>
      <section className="admin-login-panel">
        <Link aria-label="Return to Orchid storefront" className="admin-brand" to="/">
          <span className="admin-brand-wordmark">ORCHID</span>
          <span>EVENT DECORATORS & FLORISTS<small>STUDIO ADMIN</small></span>
        </Link>
        <div className="admin-login-content">
          <span className="admin-overline">PRIVATE ADMIN ACCESS</span>
          <h1>Welcome back.</h1>
          <p>Sign in to manage your products, prices, and catalogue imagery.</p>
          {DEMO_AUTH_ENABLED && (
            <p className="admin-login-demo-note" role="note">
              Development preview sign-in is enabled. Catalogue changes are
              not saved, and this mode is unavailable in production.
            </p>
          )}
          <form className="admin-form" onSubmit={handleSubmit}>
            <label>
              Email address
              <input autoComplete="username" autoFocus onChange={(event) => setEmail(event.target.value)} placeholder="admin@example.com" required type="email" value={email} />
            </label>
            <div className="admin-password-field">
              <label htmlFor="admin-password">Password</label>
              <div className="admin-password-input">
                <input id="admin-password" autoComplete="current-password" onChange={(event) => setPassword(event.target.value)} placeholder="Enter your password" required type={showPassword ? "text" : "password"} value={password} />
                <button
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  aria-pressed={showPassword}
                  onClick={() => setShowPassword((visible) => !visible)}
                  type="button"
                >
                  {showPassword ? "Hide" : "Show"}
                </button>
              </div>
            </div>
            {error && <p className="admin-alert" role="alert">{error}</p>}
            <button className="admin-primary-button" disabled={isSubmitting} type="submit">
              {isSubmitting ? "Signing in..." : "Sign in to dashboard"}
              <span aria-hidden="true">→</span>
            </button>
          </form>
          <Link className="admin-back-link" to="/">← Back to the storefront</Link>
        </div>
        <p className="admin-login-footer">SECURE ADMIN PORTAL <span>·</span> ORCHID FLORIST</p>
      </section>
    </main>
  );
}

export default AdminLogin;