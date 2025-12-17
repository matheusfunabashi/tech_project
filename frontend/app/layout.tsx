import "./globals.css";
import { ReactNode } from "react";
import { WalletProvider } from "../context/WalletContext";
import Navbar from "../components/Navbar";

export const metadata = {
  title: "Iberia Predict | Teaching Prototype",
  description: "Spain/EU-focused educational prediction market prototype",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <WalletProvider>
          <Navbar />
          <main className="container">{children}</main>
        </WalletProvider>
      </body>
    </html>
  );
}

