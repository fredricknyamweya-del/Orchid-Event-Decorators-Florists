import AnnouncementBar from "./components/layout/AnnouncementBar.jsx";
import Header from "./components/layout/Header.jsx";
import Footer from "./components/layout/Footer.jsx";
import Hero from "./components/sections/Hero.jsx";
import TrustStrip from "./components/sections/TrustStrip.jsx";
import Shop from "./components/sections/Shop.jsx";
import Portfolio from "./components/sections/Portfolio.jsx";
import OurStory from "./components/sections/OurStory.jsx";
import InquirySection from "./components/sections/InquirySection.jsx";
import Contact from "./components/sections/Contact.jsx";
import Reviews from "./components/sections/Reviews.jsx";
import CartDrawer from "./components/shop/CartDrawer.jsx";
import { CartProvider } from "./context/CartContext.jsx";
import { ProductsProvider } from "./context/ProductsContext.jsx";
import { Routes, Route, Navigate, useLocation, useNavigate } from "react-router-dom";
import { lazy, Suspense, useCallback, useEffect, useState } from "react";
import { useActiveSection } from "./hooks/useActiveSection.js";
import Seo from "./components/Seo.jsx";
import NotFound from "./pages/NotFound.jsx";
import {
  ADMIN_DESCRIPTION,
  ADMIN_TITLE,
  HOME_DESCRIPTION,
  HOME_TITLE,
} from "./seo/copy.js";
import { businessJsonLd } from "./seo/jsonld.js";
import FlowerPage from "./pages/FlowerPage.jsx";
import ServicePage from "./pages/ServicePage.jsx";
import { api, DEMO_AUTH_ENABLED, SESSION_EXPIRED_EVENT } from "./api.js";

const AdminLogin = lazy(() => import("./pages/admin/AdminLogin.jsx"));
const AdminLayout = lazy(() => import("./pages/admin/AdminLayout.jsx"));
const ProductsPage = lazy(() => import("./pages/admin/ProductsPage.jsx"));
const ReviewsModeration = lazy(() => import("./pages/admin/ReviewsModeration.jsx"));
const RequestsPage = lazy(() => import("./pages/admin/RequestsPage.jsx"));

function RouteHashScroller() {
  const { pathname, hash } = useLocation();

  useEffect(() => {
    if (!hash) return;
    document.getElementById(decodeURIComponent(hash.slice(1)))?.scrollIntoView();
  }, [hash, pathname]);

  return null;
}

const trackedSections = [
  "home",
  "shop",
  "portfolio",
  "story",
  "inquiry",
  "contact",
  "reviews",
];

const ADMIN_IDLE_TIMEOUT_MS = 15 * 60 * 1000;
const ADMIN_SESSION_REFRESH_MS = 5 * 60 * 1000;
const ADMIN_FILE_PICKER_EVENT = "orchid-admin-file-picker";

function Storefront() {
  const activeSection = useActiveSection(trackedSections);

  return (
    <>
      <Seo
        description={HOME_DESCRIPTION}
        jsonLd={businessJsonLd()}
        path="/"
        title={HOME_TITLE}
      />
      <CartProvider>
        <div className="min-h-screen bg-cream text-wine-brown">
          <AnnouncementBar />
          <Header activeSection={activeSection} />
          <main>
            <Hero />
            <TrustStrip />
            <Shop />
            <Portfolio />
            <OurStory />
            <InquirySection />
            <Contact />
            <Reviews />
          </main>
          <Footer />
          <CartDrawer />
        </div>
      </CartProvider>
    </>
  );
}

function AdminArea({ requireLogin = false }) {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  const [authenticated, setAuthenticated] = useState(DEMO_AUTH_ENABLED ? false : null);
  const [checkingSession, setCheckingSession] = useState(!DEMO_AUTH_ENABLED);
  const handleSignOut = useCallback(() => setAuthenticated(false), []);

  useEffect(() => {
    if (DEMO_AUTH_ENABLED) return undefined;
    let active = true;
    api.currentAdmin()
      .then(() => {
        if (active) setAuthenticated(true);
      })
      .catch(() => {
        if (active) setAuthenticated(false);
      })
      .finally(() => {
        if (active) setCheckingSession(false);
      });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    function handleSessionExpired(event) {
      setAuthenticated(false);
      navigate("/admin/login", {
        replace: true,
        state: { message: event.detail?.message || "Session expired. Please sign in again." },
      });
    }

    window.addEventListener(SESSION_EXPIRED_EVENT, handleSessionExpired);
    return () => window.removeEventListener(SESSION_EXPIRED_EVENT, handleSessionExpired);
  }, [navigate]);

  useEffect(() => {
    if (!authenticated || DEMO_AUTH_ENABLED) return undefined;

    let lastActivityAt = Date.now();
    let lastSessionRefreshAt = lastActivityAt;
    let idleTimeout;
    let expired = false;
    let filePickerOpen = false;

    function expireSession() {
      if (expired) return;
      expired = true;
      void api.logout().catch(() => {});
      setAuthenticated(false);
      navigate("/admin/login", {
        replace: true,
        state: { message: "You were signed out after 15 minutes of inactivity." },
      });
    }

    function scheduleIdleTimeout() {
      window.clearTimeout(idleTimeout);
      idleTimeout = window.setTimeout(expireSession, ADMIN_IDLE_TIMEOUT_MS);
    }

    function recordActivity() {
      if (filePickerOpen) return;
      const now = Date.now();
      if (now - lastActivityAt >= ADMIN_IDLE_TIMEOUT_MS) {
        expireSession();
        return;
      }
      if (now - lastActivityAt < 1000) return;

      lastActivityAt = now;
      scheduleIdleTimeout();
      if (now - lastSessionRefreshAt >= ADMIN_SESSION_REFRESH_MS) {
        lastSessionRefreshAt = now;
        void api.currentAdmin().catch(() => {});
      }
    }

    function handleFilePicker(event) {
      if (event.detail?.open) {
        filePickerOpen = true;
        window.clearTimeout(idleTimeout);
        return;
      }
      if (!filePickerOpen) return;
      filePickerOpen = false;
      lastActivityAt = Date.now();
      scheduleIdleTimeout();
    }

    function resumeAfterFilePicker() {
      if (!filePickerOpen) return;
      filePickerOpen = false;
      lastActivityAt = Date.now();
      scheduleIdleTimeout();
    }

    const activityEvents = ["pointerdown", "keydown", "mousemove", "scroll", "touchstart"];
    activityEvents.forEach((eventName) => {
      window.addEventListener(eventName, recordActivity, { passive: true });
    });
    window.addEventListener(ADMIN_FILE_PICKER_EVENT, handleFilePicker);
    document.addEventListener("visibilitychange", recordActivity);
    window.addEventListener("focus", resumeAfterFilePicker);
    window.addEventListener("focus", recordActivity);
    scheduleIdleTimeout();

    return () => {
      window.clearTimeout(idleTimeout);
      activityEvents.forEach((eventName) => {
        window.removeEventListener(eventName, recordActivity);
      });
      window.removeEventListener(ADMIN_FILE_PICKER_EVENT, handleFilePicker);
      document.removeEventListener("visibilitychange", recordActivity);
      window.removeEventListener("focus", resumeAfterFilePicker);
      window.removeEventListener("focus", recordActivity);
    };
  }, [authenticated, navigate]);

  return (
    <>
      <Seo
        description={ADMIN_DESCRIPTION}
        path={pathname}
        title={ADMIN_TITLE}
        noindex
      />
      {checkingSession ? null : requireLogin && authenticated ? (
        <Navigate to="/admin" replace />
      ) : !authenticated ? (
        <AdminLogin onSignedIn={setAuthenticated} />
      ) : (
        <AdminLayout onSignOut={handleSignOut}>
          {pathname.startsWith("/admin/reviews")
            ? <ReviewsModeration />
            : pathname.startsWith("/admin/requests")
              ? <RequestsPage />
              : <ProductsPage />}
        </AdminLayout>
      )}
    </>
  );
}

function App() {
  return (
    <ProductsProvider>
      <RouteHashScroller />
      <Suspense fallback={null}>
        <Routes>
          <Route path="/" element={<Storefront />} />
          <Route path="/flowers/:slug" element={<FlowerPage />} />
          <Route path="/services/:slug" element={<ServicePage />} />
          <Route path="/admin/login" element={<AdminArea requireLogin />} />
          <Route path="/admin" element={<AdminArea />} />
          <Route path="/admin/*" element={<AdminArea />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </Suspense>
    </ProductsProvider>
  );
}

export default App;