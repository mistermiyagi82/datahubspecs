/** @type {import('next').NextConfig} */
const nextConfig = {
  // Produces a minimal standalone server suitable for Docker / Railway
  output: "standalone",

  // Proxy all /api/* requests to the backend.
  // Set BACKEND_URL in Railway's environment panel for the frontend service.
  async rewrites() {
    const backendUrl = process.env.BACKEND_URL ?? "http://localhost:8000";
    return [
      {
        source: "/api/:path*",
        destination: `${backendUrl}/:path*`,
      },
    ];
  },
};

module.exports = nextConfig;
