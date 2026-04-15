'use client';

import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import type { ConnectionStatus } from '@/lib/types';

interface UploadZoneProps {
  onUpload: (file: File) => void;
  connectionStatus: ConnectionStatus;
  file: { name: string; size: number; type: string } | null;
  uploadProgress: number;
  completedChecks: number;
  totalChecks: number;
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

export default function UploadZone({
  onUpload,
  connectionStatus,
  file,
  uploadProgress,
  completedChecks,
  totalChecks,
}: UploadZoneProps) {
  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      if (acceptedFiles.length > 0) {
        onUpload(acceptedFiles[0]);
      }
    },
    [onUpload]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    maxSize: 200 * 1024 * 1024,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
      'application/json': ['.json'],
      'application/xml': ['.xml'],
      'text/xml': ['.xml'],
    },
    multiple: false,
    disabled: connectionStatus !== 'idle',
  });

  const isUploading = connectionStatus !== 'idle';

  return (
    <AnimatePresence mode="wait">
      {isUploading && file ? (
        <motion.div
          key="compact"
          initial={{ opacity: 0, y: -12 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.3 }}
          className="mb-6 mt-4"
        >
          <div className="bg-surface-container-lowest rounded-2xl p-4 shadow-ambient">
            <div className="flex items-center gap-4 mb-3">
              <div className="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center flex-shrink-0">
                <span className="material-symbols-outlined text-primary">
                  description
                </span>
              </div>
              <div className="flex-1 min-w-0">
                <p className="font-semibold text-on-surface text-sm truncate">
                  {file.name}
                </p>
                <p className="text-xs text-on-surface-variant">
                  {formatBytes(file.size)}
                </p>
              </div>
              {connectionStatus === 'complete' && (
                <span className="material-symbols-outlined text-secondary text-xl">
                  check_circle
                </span>
              )}
              {connectionStatus === 'error' && (
                <span className="material-symbols-outlined text-error text-xl">
                  error
                </span>
              )}
            </div>

            {/* Upload progress */}
            {connectionStatus === 'connecting' && uploadProgress < 100 && (
              <div>
                <div className="flex justify-between text-xs text-on-surface-variant mb-1">
                  <span>Uploaden...</span>
                  <span>{uploadProgress}%</span>
                </div>
                <div className="h-1.5 bg-surface-container-high rounded-full overflow-hidden">
                  <motion.div
                    className="h-full bg-primary rounded-full"
                    initial={{ width: 0 }}
                    animate={{ width: `${uploadProgress}%` }}
                    transition={{ ease: 'linear', duration: 0.1 }}
                  />
                </div>
              </div>
            )}

            {/* Analysis progress */}
            {(connectionStatus === 'streaming' || (connectionStatus === 'connecting' && uploadProgress === 100)) && (
              <div>
                <div className="flex justify-between text-xs text-on-surface-variant mb-1">
                  <span>Analyseren...</span>
                  <span>{completedChecks} / {totalChecks > 0 ? totalChecks : '…'} controles</span>
                </div>
                <div className="h-1.5 bg-surface-container-high rounded-full overflow-hidden">
                  <motion.div
                    className="h-full bg-primary rounded-full"
                    animate={{ width: totalChecks > 0 ? `${(completedChecks / totalChecks) * 100}%` : '0%' }}
                    transition={{ ease: 'easeOut', duration: 0.3 }}
                  />
                </div>
              </div>
            )}
          </div>
        </motion.div>
      ) : (
        <motion.div
          key="full"
          initial={{ opacity: 1 }}
          exit={{ opacity: 0, height: 0 }}
          transition={{ duration: 0.4 }}
        >
          <div className="py-16 flex flex-col items-center text-center max-w-lg mx-auto">
            <h1 className="text-display-sm text-on-surface mb-3">
              Bestandscontrole
            </h1>
            <p className="text-on-surface-variant text-body-lg mb-10 leading-relaxed">
              De Civic Curator valideert de integriteit van uw data. Upload uw
              bronbestand om de structurele analyse te starten.
            </p>

            <div
              {...getRootProps()}
              className={`w-full bg-surface-container-lowest rounded-2xl p-12 flex flex-col items-center cursor-pointer transition-colors shadow-ambient group ${
                isDragActive
                  ? 'bg-primary/5'
                  : 'hover:bg-surface-container-low/50'
              }`}
            >
              <input {...getInputProps()} />
              <span className="material-symbols-outlined text-5xl text-outline mb-4 group-hover:text-primary transition-colors">
                cloud_upload
              </span>
              <p className="text-on-surface font-semibold mb-1">
                {isDragActive
                  ? 'Laat het bestand los'
                  : 'Sleep uw bestand hierheen'}
              </p>
              <p className="text-on-surface-variant text-sm mb-4">
                of{' '}
                <span className="text-primary font-medium">
                  klik om te bladeren
                </span>
              </p>
              <div className="flex gap-2">
                {['CSV', 'XLSX', 'JSON', 'XML', 'max 200 MB'].map((label) => (
                  <span
                    key={label}
                    className="px-2.5 py-1 bg-surface-container-high rounded-full text-xs font-medium text-on-surface-variant tracking-wide"
                  >
                    {label}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
