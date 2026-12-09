import Logo from "./components/layout/Logo.jsx";

function App() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-cream px-6 py-16 text-wine-brown">
      <div className="flex max-w-xl flex-col items-center text-center">
        <p className="eyebrow mb-8 text-rose">Nairobi · Kenya</p>
        <Logo />
        <h1 className="mt-8 font-display text-5xl font-light leading-[0.98] sm:text-6xl">
          Flowers for the moments that matter.
        </h1>
        <p className="mt-6 max-w-sm text-sm leading-7 text-wine-muted">
          Floristry and event styling, thoughtfully made in Nairobi. [EDIT]
        </p>
      </div>
    </main>
  );
}

export default App;