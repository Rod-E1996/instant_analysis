import { useRef, useState } from 'react';

interface FileDropzoneProps {
  file: File | null;
  disabled?: boolean;
  onFileSelect: (file: File | null) => void;
  onAnalyze: () => void;
}

const ACCEPTED_EXTENSIONS = ['.csv', '.xlsx'];

export function FileDropzone({
  file,
  disabled = false,
  onFileSelect,
  onAnalyze,
}: FileDropzoneProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleFiles = (nextFile: File | null) => {
    if (!nextFile) {
      return;
    }

    const extension = `.${nextFile.name.split('.').pop()?.toLowerCase() ?? ''}`;
    if (!ACCEPTED_EXTENSIONS.includes(extension)) {
      onFileSelect(null);
      return;
    }

    onFileSelect(nextFile);
  };

  return (
    <div className="dropzone-card">
      <div
        className={`dropzone ${isDragging ? 'is-dragging' : ''}`}
        onDragEnter={(event) => {
          event.preventDefault();
          setIsDragging(true);
        }}
        onDragOver={(event) => {
          event.preventDefault();
        }}
        onDragLeave={(event) => {
          event.preventDefault();
          setIsDragging(false);
        }}
        onDrop={(event) => {
          event.preventDefault();
          setIsDragging(false);
          handleFiles(event.dataTransfer.files.item(0));
        }}
        onClick={() => inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          hidden
          type="file"
          accept=".csv,.xlsx"
          onChange={(event) => handleFiles(event.target.files?.item(0) ?? null)}
        />

        <span className="dropzone-badge">CSV / XLSX</span>
        <h3>Arrastra tu archivo aqui o haz clic para seleccionarlo.</h3>
        <p>
          El backend validara el archivo, perfilará columnas y generará
          sugerencias listas para tu dashboard.
        </p>

        <div className="file-pill-row">
          <span className="file-pill">{file ? file.name : 'Ningun archivo cargado'}</span>
          <button
            className="primary-button"
            type="button"
            disabled={!file || disabled}
            onClick={(event) => {
              event.stopPropagation();
              onAnalyze();
            }}
          >
            {disabled ? 'Analizando...' : 'Analizar archivo'}
          </button>
        </div>
      </div>
    </div>
  );
}