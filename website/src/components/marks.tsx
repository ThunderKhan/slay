// Neutral icons for supported development ecosystems, not vendor branding.
import { Box, Braces, Code, Coffee, Cuboid, Database, FileCode, Folder, Gamepad2, Hammer, Layers, Package, Terminal, Workflow, Wrench } from "lucide-react";
export const tools = ["Node", "Python", "Java", "Rust", "C++", ".NET", "Dart", "Android", "Godot", "Unity", "Scala", "Elixir", "Haskell", "Clojure", "Elm"];
export function Mark({
  index,
  className = "",
}: {
  index: number;
  className?: string;
}) {
  const Icon = [Package, Code, Coffee, Box, Braces, Database, FileCode, Layers, Gamepad2, Cuboid, Workflow, Hammer, Folder, Terminal, Wrench][index];
  return <Icon className={className} role="img" aria-label={tools[index]} strokeWidth={1.5} />;
}
