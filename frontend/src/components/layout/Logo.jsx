import { business } from "../../data/business.js";

function Logo() {
  return (
    <a
      aria-label={`${business.name} home`}
      className="inline-flex max-w-full flex-col items-center text-wine-brown no-underline"
      href="#home"
    >
      <span className="max-w-full font-display text-xl font-medium leading-tight tracking-wide sm:text-3xl sm:leading-none lg:text-4xl">
        {business.name}
      </span>
    </a>
  );
}

export default Logo;