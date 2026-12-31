import "./globals.css";
import type { Metadata } from "next";
export const metadata:Metadata={title:"SLAY — Reclaim your developer disk",description:"A native, open-source developer cleanup workbench written in Blood. Find, review and reclaim on supported platforms.", robots:{index:false,follow:false},icons:{icon:"/assets/mark.svg"}};
export default function Layout({children}:{children:React.ReactNode}){return <html lang="en"><body className="antialiased">{children}</body></html>}