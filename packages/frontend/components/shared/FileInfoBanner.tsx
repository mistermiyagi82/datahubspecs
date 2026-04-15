interface FileInfoBannerProps {
  name: string;
  size: number;
  type: string;
}

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function formatIcon(type: string): string {
  if (type.includes("csv") || type.includes("text")) return "csv";
  if (type.includes("excel") || type.includes("spreadsheet")) return "table";
  if (type.includes("json")) return "data_object";
  if (type.includes("xml")) return "code";
  return "description";
}

export function FileInfoBanner({ name, size, type }: FileInfoBannerProps) {
  return (
    <div className="flex items-center gap-4 bg-surface-container-low rounded-xl px-5 py-4">
      <span className="material-symbols-outlined text-primary text-2xl">
        {formatIcon(type)}
      </span>
      <div className="flex flex-col">
        <span className="text-body-lg font-medium text-on-surface">{name}</span>
        <span className="text-body-md text-on-surface-variant">
          {formatFileSize(size)}
        </span>
      </div>
    </div>
  );
}
