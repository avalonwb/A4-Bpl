import { useState } from 'react';
import { UploadOutlined } from '@ant-design/icons';
import { Button, Progress, Upload, message } from 'antd';

const FileUpload = ({ collectionName = 't_major', onUploadingChange }) => {
  const [uploading, setUploading] = useState(false);
  const [uploadPercent, setUploadPercent] = useState(0);

  // 内部状态变化时通知父组件
  const updateUploading = (status) => {
    setUploading(status);
    onUploadingChange?.(status);
  };

  const uploadProps = {
    name: 'file',
    accept: '.pdf',
    maxCount: 1,
    showUploadList: false,
    disabled: uploading,
    data: { collection_name: collectionName },
    beforeUpload: (file) => {
      const isPdf = file.type === 'application/pdf';
      const isLt2M = file.size / 1024 / 1024 < 2;
      if (!isPdf) { message.error('仅支持上传 PDF 格式的文件！'); return Upload.LIST_IGNORE; }
      if (!isLt2M) { message.error('文件大小不能超过 2MB！'); return Upload.LIST_IGNORE; }
      return true;
    },
    customRequest: ({ file, data, onProgress, onSuccess, onError }) => {
      const xhr = new XMLHttpRequest();
      const formData = new FormData();
      formData.append('file', file);
      Object.entries(data || {}).forEach(([k, v]) => formData.append(k, v));

      xhr.timeout = 300_000; // 5分钟超时
      xhr.upload.onprogress = (e) => {
        if (e.lengthComputable) onProgress({ percent: Math.round((e.loaded / e.total) * 100) });
      };
      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          try { onSuccess(JSON.parse(xhr.responseText)); } catch { onSuccess(xhr.responseText); }
        } else {
          onError(new Error(`HTTP ${xhr.status}`));
        }
      };
      xhr.ontimeout = () => onError(new Error('UPLOAD_TIMEOUT'));
      xhr.onerror = () => onError(new Error('NETWORK_ERROR'));
      xhr.open('POST', 'http://127.0.0.1:8000/upload');
      xhr.send(formData);
      return { abort: () => xhr.abort() };
    },
    onChange: (info) => {
      if (info.file.status === 'uploading') {
        updateUploading(true);
        setUploadPercent(info.file.percent ? Math.round(info.file.percent) : 0);
      } else if (info.file.status === 'done') {
        updateUploading(false);
        setUploadPercent(100);
        const res = info.file.response;
        if (res?.code === 200 || res?.message === 'success') {
          message.success(`已成功上传 ${res.data?.length ?? ''} 个文档`);
        } else {
          message.error(res?.message || '上传失败');
        }
      } else if (info.file.status === 'error') {
        updateUploading(false);
        setUploadPercent(0);
        message.error(
          info.file.error?.message === 'UPLOAD_TIMEOUT'
            ? '上传超时，文件可能过大或服务端处理时间过长'
            : '文件上传失败，请检查网络后重试'
        );
      }
    },
  };

  return (
    <div>
      {/* 进度条跟随上传组件渲染 */}
      {uploading && (
        <div className="mb-2">
          <Progress percent={uploadPercent} size="small" status="active" strokeColor="#1677ff" />
        </div>
      )}
      <Upload {...uploadProps}>
        <Button icon={<UploadOutlined />} disabled={uploading} loading={uploading}>
          {uploading ? '上传中...' : '上传'}
        </Button>
      </Upload>
    </div>
  );
};

export default FileUpload;
