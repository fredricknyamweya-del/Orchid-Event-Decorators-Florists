import { business } from "../../data/business.js";

function Logo() {
  return (
    <a
      aria-label={`${business.name} home`}
      className="inline-flex flex-col items-center text-wine-brown no-underline"
      href="#home"
    >
      <span className="font-display text-2xl font-medium leading-none tracking-wide sm:text-3xl lg:text-4xl">
        {business.name}
      </span>
    </a>
  );
}

export default Logo;