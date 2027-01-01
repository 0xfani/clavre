const steps = [
  {
    title: "1. Connect",
    description: "Install Clavre locally and try the XLNet example in Hermes.",
    illustration: (
      <svg width="52" height="52" viewBox="0 0 52 52" fill="none" aria-hidden="true" className="mb-md">
        <circle cx="14" cy="26" r="7" fill="#FED7AA" fillOpacity="0.55" stroke="#18181B" strokeWidth="1.5" />
        <circle cx="38" cy="26" r="7" fill="#A5F3FC" fillOpacity="0.55" stroke="#18181B" strokeWidth="1.5" />
        <path d="M21 26H31" stroke="#18181B" strokeWidth="1.5" strokeLinecap="round" />
        <path d="M28 22.5L31.5 26L28 29.5" stroke="#18181B" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    title: "2. Monitor",
    description: "On your own Fly Sprite, schedule checks of the demo note in Box.",
    illustration: (
      <svg width="52" height="52" viewBox="0 0 52 52" fill="none" aria-hidden="true" className="mb-md">
        <rect x="11" y="10" width="22" height="28" rx="3" stroke="#18181B" strokeWidth="1.5" />
        <path d="M16 18H28M16 24H25M16 30H22" stroke="#18181B" strokeWidth="1.5" strokeLinecap="round" />
        <circle cx="35" cy="34" r="9" fill="#A5F3FC" fillOpacity="0.55" stroke="#18181B" strokeWidth="1.5" />
        <path d="M35 29.5V34L38 36" stroke="#18181B" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    title: "3. Review",
    description: "Compare the evidence in your agent and decide what to keep.",
    illustration: (
      <svg width="52" height="52" viewBox="0 0 52 52" fill="none" aria-hidden="true" className="mb-md">
        <rect x="10" y="10" width="20" height="26" rx="3" stroke="#18181B" strokeWidth="1.5" />
        <rect x="20" y="16" width="22" height="26" rx="3" fill="#FAFAF9" stroke="#18181B" strokeWidth="1.5" />
        <rect x="24" y="23" width="14" height="5" rx="1.5" fill="#D8B4FE" fillOpacity="0.7" />
        <path d="M24 22H36M24 33H33" stroke="#18181B" strokeWidth="1.5" strokeLinecap="round" />
      </svg>
    ),
  },
];

export function HowItWorks() {
  return (
    <section id="how-it-works" className="pb-16 md:pb-24">
      <div className="mx-auto max-w-[1200px] px-md md:px-xl lg:px-10">
        <div className="grid grid-cols-1 gap-2xl border-t border-border pt-6 md:grid-cols-3 md:gap-xl md:pt-8">
          {steps.map((step) => (
            <div key={step.title}>
              {step.illustration}
              <h3 className="font-h3 text-[20px] leading-[28px] text-on-background md:text-h3">
                {step.title}
              </h3>
              <p className="mt-sm max-w-[320px] font-body text-body-md text-text-secondary text-pretty">
                {step.description}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
