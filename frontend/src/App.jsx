import Logo from "./components/layout/Logo.jsx";
import AnnouncementBar from "./components/layout/AnnouncementBar.jsx";
import Header from "./components/layout/Header.jsx";
import StickyMobileBar from "./components/layout/StickyMobileBar.jsx";
import Footer from "./components/layout/Footer.jsx";
import Hero from "./components/sections/Hero.jsx";
import TrustStrip from "./components/sections/TrustStrip.jsx";
import Shop from "./components/sections/Shop.jsx";
import CartDrawer from "./components/shop/CartDrawer.jsx";
import { CartProvider } from "./context/CartContext.jsx";
import { useActiveSection } from "./hooks/useActiveSection.js";

const trackedSections = ["home", "shop", "story", "inquiry", "contact"];

function App() {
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
          <section aria-label="Our Story" className="layout-placeholder" id="story" />
          <section aria-label="Inquiry" className="layout-placeholder" id="inquiry" />
          <section aria-label="Contact" className="layout-placeholder" id="contact">
            <div className="flex min-h-[65svh] items-center justify-center px-6">
              <Logo />
            </div>
          </section>
        </main>
        <Footer />
        <StickyMobileBar />
        <CartDrawer />
      </div>
    </CartProvider>
  );
}

export default App;