import { Header, Footer } from "@/components/chrome";
import { Hero } from "@/components/hero";
import { Closing } from "@/components/install";
import { Preview, Workflow, Benchmarks, Platforms } from "@/components/bands";
export default function Home(){return <div className="site-page"><Header/><main id="main"><Hero/><Preview/><Workflow/><Benchmarks/><Platforms/><Closing/></main><Footer/></div>}