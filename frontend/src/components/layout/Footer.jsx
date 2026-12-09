import Logo from "./Logo.jsx";

function Footer() {
  return (
    <footer className="site-footer">
      <div className="mx-auto flex max-w-[90rem] flex-col items-center gap-5 px-6 py-10 text-center sm:flex-row sm:justify-between sm:text-left">
        <Logo />
        <p className="text-xs leading-6 text-cream/70">
          Thoughtfully made in Nairobi. [EDIT]
        </p>
        <a className="footer-link" href="#contact">
          Get in touch
        </a>
      </div>
    </footer>
  );
}

export default Footer;