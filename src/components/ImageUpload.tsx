'use client'

import { useState } from 'react';

interface ImageUploadProps {
  onImageUpload: (file: File) => void;
}

export default function ImageUpload({ onImageUpload }: ImageUploadProps) {
  const [dragActive, setDragActive] = useState(false);
  const [preview, setPreview] = useState<string | null>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      if (file.type.startsWith('image/')) {
        handleFile(file);
      }
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  // ✅ Helper to preview + trigger upload
  const handleFile = (file: File) => {
    if (file.size > 10 * 1024 * 1024) {
      alert('File too large! Please select an image under 10MB.');
      return;
    }

    // Create preview
    const reader = new FileReader();
    reader.onloadend = () => setPreview(reader.result as string);
    reader.readAsDataURL(file);

    // Send to parent (page.tsx)
    onImageUpload(file);
  };

  return (
    <div style={{
      width: '100%',
      maxWidth: '420px',
      margin: '0 auto',
      textAlign: 'center',
    }}>
      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        style={{
          border: `2px dashed ${dragActive ? '#ff6b6b' : '#1a202c'}`,
          borderRadius: '12px',
          padding: '32px 20px',
          background: dragActive ? '#2d3748' : '#1a1a2e',
          transition: 'all 0.3s ease',
          cursor: 'pointer',
          position: 'relative',
        }}
      >
        <div style={{
          fontSize: '42px',
          marginBottom: '12px',
          color: dragActive ? '#ff6b6b' : '#a0aec0',
        }}>
          🩻
        </div>

        <h3 style={{
          fontSize: '18px',
          fontWeight: '600',
          color: 'white',
          marginBottom: '6px',
        }}>
          Upload Mammogram or Breast Image
        </h3>

        <p style={{
          fontSize: '14px',
          color: '#a0aec0',
          marginBottom: '18px',
        }}>
          Drag and drop or click to browse
        </p>

        <label style={{
          display: 'inline-block',
          padding: '10px 20px',
          background: 'linear-gradient(135deg, #e53e3e, #c53030)',
          color: 'white',
          borderRadius: '8px',
          fontWeight: 600,
          cursor: 'pointer',
        }}>
          Choose File
          <input
            type="file"
            accept="image/*"
            onChange={handleFileSelect}
            style={{ display: 'none' }}
          />
        </label>

        <div style={{
          fontSize: '12px',
          color: '#a0aec0',
          marginTop: '10px'
        }}>
          Supported: JPG, PNG, DICOM • Max 10 MB
        </div>
      </div>

      {preview && (
        <div style={{
          marginTop: '20px',
          borderRadius: '10px',
          overflow: 'hidden',
          background: '#2d3748',
          padding: '8px',
        }}>
          <img
            src={preview}
            alt="Preview"
            style={{
              width: '100%',
              borderRadius: '8px',
              objectFit: 'cover',
              maxHeight: '300px',
            }}
          />
        </div>
      )}
    </div>
  );
}
