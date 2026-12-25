import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Trajectory — Career Intelligence",
  description: "A personal career intelligence and development system.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
