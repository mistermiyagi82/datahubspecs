// App layout — header and nav are managed by each page directly
// since they need access to live dashboard state.
export default function AppLayout({ children }: { children: React.ReactNode }) {
  return <>{children}</>
}
