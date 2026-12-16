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
import { Routes, Route, Navigate } from "react-router-dom";
import { useState } from "react";
import { useActiveSection } from "./hooks/useActiveSection.js";
import AdminLogin from "./pages/admin/AdminLogin.jsx";
import AdminLayout from "./pages/admin/AdminLayout.jsx";
import ProductsPage from "./pages/admin/ProductsPage.jsx";

const trackedSections = [
  "home",
  "shop",
  "portfolio",
  "story",
  "inquiry",
  "contact",
  "reviews",
];

function Storefront() {
  const activeSection = useActiveSection(trackedSections);

  return (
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
  );
}

function AdminArea({ requireLogin = false }) {
  const [token, setToken] = useState(() =>
    window.sessionStorage.getItem("orchid-admin-token"),
  );

  if (requireLogin && token) {
    return <Navigate to="/admin" replace />;
  }

  if (!token) return <AdminLogin onSignedIn={setToken} />;

  return (
    <AdminLayout onSignOut={() => setToken(null)}>
      <ProductsPage />
    </AdminLayout>
  );
}

function App() {
  return (
    <ProductsProvider>
      <Routes>
        <Route path="/" element={<Storefront />} />
        <Route path="/admin/login" element={<AdminArea requireLogin />} />
        <Route path="/admin" element={<AdminArea />} />
        <Route path="/admin/*" element={<AdminArea />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </ProductsProvider>
  );
}

export default App;