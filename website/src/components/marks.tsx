import Image from "next/image";

// Original-color brand marks from the pinned Devicon collection.
// See public/assets/tech/NOTICE.txt for source and trademark attribution.
export const tools = ["Node.js", "Python", "Java", "Rust", "C++", ".NET", "Dart", "Android", "Godot", "Unity", "Scala", "Elixir", "Haskell", "Clojure", "Elm"];
const marks = ["nodejs", "python", "java", "rust", "cplusplus", "dotnetcore", "dart", "android", "godot", "unity", "scala", "elixir", "haskell", "clojure", "elm"];

export function Mark({
  index,
  className = "",
}: {
  index: number;
  className?: string;
}) {
  return <Image src={`/assets/tech/${marks[index]}.svg`} width={32} height={32} alt="" className={`${className} shrink-0 object-contain`} unoptimized />;
}
