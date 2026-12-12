import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "The Price of Connection",
  description: "Satellites connect us. An interactive investigation of the hidden price of that connection: connectivity, orbital crowding and the atmosphere.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
