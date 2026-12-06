import type { ReactNode } from "react";

export const metadata = {
  title: "Campus Placement Platform",
  description: "Evidence-backed skills and placement operations for institutions.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body
        style={{
          margin: 0,
          fontFamily: "system-ui, sans-serif",
          background: "#f4f5f7",
          color: "#1f2933",
        }}
      >
        {children}
      </body>
    </html>
  );
}
