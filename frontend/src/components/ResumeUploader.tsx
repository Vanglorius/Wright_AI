'use client';

import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, Check } from 'lucide-react';
import { uploadResume } from '@/lib/api';

interface ResumeUploaderProps {
  onUploaded: (resume: { id: string; name: string }) => void;
}

export default function ResumeUploader({ onUploaded }: ResumeUploaderProps) {
  const [uploading, setUploading] = useState(false);
  const [uploaded, setUploaded] = useState<{ id: string; name: string } | null>(null);
  const [error, setError] = useState('');

  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      const file = acceptedFiles[0];
      if (!file) return;

      setUploading(true);
      setError('');
      try {
        const resume = await uploadResume(file, file.name);
        setUploaded({ id: resume.id, name: resume.name || file.name });
        onUploaded({ id: resume.id, name: resume.name || file.name });
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to upload resume');
      } finally {
        setUploading(false);
      }
    },
    [onUploaded]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  });

  if (uploaded) {
    return (
      <div className="flex items-center gap-3 p-4 bg-green-50 border border-green-200 rounded-lg">
        <Check className="h-5 w-5 text-green-600" />
        <div>
          <p className="font-medium text-green-800">Resume uploaded</p>
          <p className="text-sm text-green-600">{uploaded.name}</p>
        </div>
        <button
          onClick={() => {
            setUploaded(null);
            setError('');
          }}
          className="ml-auto text-sm text-green-700 hover:underline"
        >
          Change
        </button>
      </div>
    );
  }

  return (
    <div>
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
          isDragActive
            ? 'border-primary-500 bg-primary-50'
            : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
        }`}
      >
        <input {...getInputProps()} />
        {uploading ? (
          <div className="flex flex-col items-center gap-2">
            <div className="animate-spin h-8 w-8 border-2 border-primary-600 border-t-transparent rounded-full" />
            <p className="text-gray-600">Parsing resume...</p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-2">
            {isDragActive ? (
              <FileText className="h-10 w-10 text-primary-500" />
            ) : (
              <Upload className="h-10 w-10 text-gray-400" />
            )}
            <p className="font-medium text-gray-700">
              {isDragActive ? 'Drop your resume here' : 'Drag & drop your resume'}
            </p>
            <p className="text-sm text-gray-500">PDF or DOCX, up to 10MB</p>
          </div>
        )}
      </div>
      {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
    </div>
  );
}
