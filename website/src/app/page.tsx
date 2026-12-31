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
      <Header />
      <main>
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
