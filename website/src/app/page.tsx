import { Header, Footer } from "@/components/chrome";
import { Hero } from "@/components/hero";
import { Closing } from "@/components/install";
import { Ports } from "@/components/ports";
import { DashboardDemo } from "@/components/demo";
import { Estimate } from "@/components/widgets";
import { Band, Setup, Miniatures, Agents, Security } from "@/components/bands";
export default function Home() {
  return (
    <div className="site-page">
      <a
        href="#main-content"
        className="fixed top-2 left-2 z-[100] inline-flex h-11 -translate-y-[150%] items-center rounded-[8px] bg-site-cobalt px-4 font-medium text-white focus:translate-y-0"
      >
        Skip to content
      </a>
      <Header />
      <main id="main-content" tabIndex={-1}>
        <Hero />
        <Band
          id="outputs"
          dark
          top={0.9286}
          bottom={0.9286}
          space={0.8333}
          headingWidth={640}
          title="See exactly what takes up space."
          sub="Use a native terminal, structured JSON or newline-delimited output. Each is local to your machine."
        >
          <Ports />
        </Band>
        <Setup />
        <Band
          id="preview"
          dark
          top={0.9286}
          headingWidth={540}
          title="Review the project before removing anything."
        >
          <DashboardDemo />
          <Miniatures />
        </Band>
        <Agents />
        <Band
          id="benchmarks"
          dark
          top={0.9286}
          bottom={0.9286}
          space={0.8333}
          title="Measured, not guessed."
        >
          <Estimate />
        </Band>
        <Security />
        <Closing />
      </main>
      <Footer />
    </div>
  );
}
