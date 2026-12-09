import AnnouncementBar from "./components/layout/AnnouncementBar.jsx";
import Header from "./components/layout/Header.jsx";
import StickyMobileBar from "./components/layout/StickyMobileBar.jsx";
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
import { useActiveSection } from "./hooks/useActiveSection.js";

const trackedSections = [
  "home",
  "shop",
  "portfolio",
  "story",
  "inquiry",
  "contact",
  "reviews",
];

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
          <Portfolio />
          <OurStory />
          <InquirySection />
          <Contact />
          <Reviews />
        </main>
        <Footer />
        <StickyMobileBar />
        <CartDrawer />
      </div>
    </CartProvider>
  );
}

export default App;