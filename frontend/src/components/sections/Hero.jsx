import { ArrowIcon } from "../ui/Icons.jsx";

function AnimatedText({ text, offset = 0, className }) {
  return (
    <span aria-hidden="true" className={className}>
      {[...text].map((character, index) => (
        <span
          className="hero-letter"
          key={`${character}-${index}`}
          style={{ "--letter-index": offset + index }}
        >
          {character === " " ? "\u00A0" : character}
        </span>
      ))}
    </span>
  );
}

export default function Hero() {
  return (
    <section
      id="home"
      className="relative min-h-[560px] bg-[#2b181b] md:min-h-[620px]"
    >
      <img
        src="/images/hero/hero-flowers.jpg"
        alt="Elegant bouquet of deep maroon roses"
        width="1600"
        height="2400"
        loading="eager"
        fetchPriority="high"
        className="hero-background-image absolute inset-0 size-full object-cover object-[68%_center]"
      />
      <div className="hero-overlay absolute inset-0 bg-gradient-to-r from-[#211114]/95 via-[#29171a]/68 to-[#211114]/5" />
      <div className="relative z-10 mx-auto flex min-h-[560px] max-w-[1440px] items-center px-6 pt-24 md:min-h-[620px] md:px-10 lg:px-14">
        <div className="hero-copy max-w-[700px] text-[#fff8ef]">
          <p className="hero-eyebrow eyebrow mb-6 text-[#dfc2b2]">
            Nairobi florals · Thoughtful celebrations
          </p>
          <h1
            aria-label="Elegance in Every Detail"
            className="hero-title font-display text-[62px] font-light leading-[.88] tracking-[-.035em] sm:text-[82px] md:text-[102px]"
          >
            <AnimatedText text="Elegance in" className="hero-title-elegance" />
            <br />
            <em className="hero-title-detail">
              <AnimatedText text="Every Detail" offset={11} />
            </em>
          </h1>
          <p className="hero-description mt-8 max-w-md text-[13px] font-light leading-7 text-[#eadfd5]">
            Artful flowers, meaningful gifts and beautifully considered events,
            crafted in Nairobi and delivered with care.
          </p>
          <div className="mt-9 flex flex-wrap gap-3">
            <a href="#shop" className="button-light">
              Shop flowers <ArrowIcon />
            </a>
            <a href="#inquiry" className="button-ghost">
              Plan an event
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}
