import type { ValidationReport, CheckConfig, FileFormat } from '@/lib/types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? '/api';

export interface CheckInfo {
  check_id: string;
  phase: number;
  name: string;
  description: string;
  formats: FileFormat[];
}

export async function uploadFile(
  file: File,
  config?: CheckConfig,
  onProgress?: (pct: number) => void
): Promise<{ report_id: string }> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    const formData = new FormData();
    formData.append('file', file);
    if (config) formData.append('config', JSON.stringify(config));

    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable && onProgress) {
        onProgress(Math.round((e.loaded / e.total) * 100));
      }
    };

    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        try {
          resolve(JSON.parse(xhr.responseText));
        } catch {
          reject(new Error('Invalid JSON response'));
        }
      } else {
        reject(new Error(`Upload failed: ${xhr.status} ${xhr.statusText}`));
      }
    };

    xhr.onerror = () => reject(new Error('Network error during upload'));
    xhr.open('POST', `${BASE_URL}/v1/validate`);
    xhr.send(formData);
  });
}

export async function fetchReport(
  reportId: string
): Promise<ValidationReport> {
  const response = await fetch(`${BASE_URL}/v1/validate/${reportId}`);

  if (!response.ok) {
    throw new Error(`Fetch report failed: ${response.status} ${response.statusText}`);
  }

  return response.json();
}

export async function fetchChecks(
  format?: FileFormat
): Promise<CheckInfo[]> {
  const params = format ? `?format=${format}` : '';
  const response = await fetch(`${BASE_URL}/v1/checks${params}`);

  if (!response.ok) {
    throw new Error(`Fetch checks failed: ${response.status} ${response.statusText}`);
  }

  return response.json();
}
