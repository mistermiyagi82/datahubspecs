"use client";

interface GlassHeaderProps {
  breadcrumb?: string;
}

export function GlassHeader({ breadcrumb }: GlassHeaderProps) {
  return (
    <nav className="sticky top-0 z-50 flex items-center justify-between px-6 py-3 bg-surface-bright/80 backdrop-blur-[12px]">
      <div className="flex items-center gap-6">
        <div className="text-primary font-black tracking-tighter text-xl">
          DataPraat
        </div>
        {breadcrumb && (
          <div className="hidden md:flex items-center gap-2 text-on-surface-variant text-body-md">
            <span className="opacity-60">Validatie</span>
            <span className="material-symbols-outlined text-xs">
              chevron_right
            </span>
            <span className="font-semibold text-primary">{breadcrumb}</span>
          </div>
        )}
      </div>
      <div className="flex items-center gap-3">
        {/* Placeholder notification icon */}
        <button
          type="button"
          className="flex items-center justify-center w-10 h-10 rounded-full hover:bg-surface-container-high transition-colors"
          aria-label="Meldingen"
        >
          <span className="material-symbols-outlined text-on-surface-variant">
            notifications
          </span>
        </button>
        {/* Placeholder avatar */}
        <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-on-primary text-label-md font-semibold">
          U
        </div>
      </div>
    </nav>
  );
}
