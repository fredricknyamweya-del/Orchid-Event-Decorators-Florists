import { business } from "../../data/business.js";

function Logo() {
  return (
    <a
      aria-label={`${business.name} (${business.shortName}) home`}
      className="inline-flex flex-col items-center text-wine-brown no-underline"
      href="#home"
    >
      <span className="font-display text-5xl font-medium leading-none tracking-wide">
        {business.name}
      </span>
      <span className="mt-2 text-[0.58rem] font-semibold uppercase tracking-[0.2em]">
        {business.shortName}
      </span>
    </a>
  );
}

export default Logo;