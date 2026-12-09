import { ArrowIcon } from "../ui/Icons.jsx";

export default function Hero() {
  return (
    <section
      id="home"
      className="relative min-h-[760px] bg-[#2b181b] md:min-h-[840px]"
    >
      <img
        src="/images/orchid-hero.png"
        alt="Sculptural orchid and rose arrangement by Orchid Event Planners and Florists"
        loading="eager"
        fetchPriority="high"
        onError={(event) => event.currentTarget.remove()}
        className="absolute inset-0 size-full object-cover object-[68%_center]"
      />
      <div className="absolute inset-0 bg-gradient-to-r from-[#211114]/95 via-[#29171a]/60 to-transparent" />
      <div className="relative z-10 mx-auto flex min-h-[760px] max-w-[1440px] items-center px-6 pt-28 md:min-h-[840px] md:px-10 lg:px-14">
        <div className="max-w-[700px] text-[#fff8ef]">
          <p className="eyebrow mb-6 text-[#dfc2b2]">
            Nairobi florals · Thoughtful celebrations
          </p>
          <h1 className="font-display text-[62px] font-light leading-[.88] tracking-[-.035em] sm:text-[82px] md:text-[102px]">
            Elegance in
            <br />
            <em>Every Detail</em>
          </h1>
          <p className="mt-8 max-w-md text-[13px] font-light leading-7 text-[#eadfd5]">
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
