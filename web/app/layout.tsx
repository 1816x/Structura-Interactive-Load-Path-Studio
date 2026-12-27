import "@fontsource-variable/inter";
import "@fontsource/ibm-plex-mono/500.css";
import "./style.css";

export const metadata = {
  title: "Structura · Load Path Studio",
  description: "Armaduras planas | Interactive 2D trusses",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es">
      <body>{children}</body>
    </html>
  );
}
