export const metadata = {
  title: "To Get Hired Dashboard",
  description: "AI GTM & Product Growth Operator job application platform",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={{ margin: 0, background: "#f8fafc", color: "#0f172a" }}>{children}</body>
    </html>
  );
}
