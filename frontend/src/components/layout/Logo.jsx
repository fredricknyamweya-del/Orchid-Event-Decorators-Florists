import { business } from "../../data/business.js";

function Logo() {
  return (
    <a
      aria-label={`${business.name} home`}
      className="inline-flex flex-col items-center text-wine-brown no-underline"
      href="#home"
    >
      <span className="font-display text-5xl font-medium leading-none tracking-wide">
        {business.name}
      </span>
    </a>
  );
}

export default Logo;