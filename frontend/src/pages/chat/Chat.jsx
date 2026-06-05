import { useState, useEffect, useRef } from 'react';
import { SendOutlined } from '@ant-design/icons';
import { Button, Input, message } from 'antd';
import FileUpload from './components/Upload.jsx';
import './Chat.scss';


const Chat = ({ messages, setMessages }) => {
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);

  const messagesEndRef = useRef(null);

    // 自动滚动到底部
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    const trimmed = input.trim();
    if (!trimmed || loading || uploading) return;

    setInput('');
    const userMsg = {
      id: `temp-${Date.now()}`, // 临时ID，避免与后端返回的id冲突
      role: 'human',
      content: trimmed,
    };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    // 设置超时, 防止后台返回时间过长
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 120_000);

    try {
      const res = await fetch('http://127.0.0.1:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          content: trimmed,
        }),
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!res.ok) throw new Error(`HTTP ${res.status}`);

      const data = await res.json();

      // 从后端返回的数组中只提取 AI 消息追加到列表
      const aiMessages = Array.isArray(data)
        ? data.filter((msg) => msg.role === 'ai')
        : [];

      if (aiMessages.length > 0) {
        setMessages((prev) => [...prev, ...aiMessages]);
      } else {
        message.warning('未收到 AI 回复');
      }
    } catch (e) {
      clearTimeout(timeoutId); // 异常时也要清除，防止内存泄漏

      if (e.name === 'AbortError') {
        message.error('请求超时，AI 响应时间过长，请稍后重试');
      } else {
        console.error(`请求失败, 错误为: ${e}`);
        message.error('发送失败，请检查网络后重试');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="chat-main flex flex-1 min-h-0 flex-col">
      {/* 顶部欢迎区域 */}
      <div className="chat-welcome border-b border-slate-200 px-6 py-6 text-center">
        <h1 className="welcome-title mb-2 text-[38px] font-bold text-slate-800">欢迎使用近屿智能课程咨询助手</h1>
      </div>

      {/* 中间消息展示区域 */}
      <div className="chat-messages flex-1 min-h-0 overflow-y-auto px-6 py-5">
        <div className="mx-auto flex max-w-6xl flex-col gap-4">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`message-row flex ${msg.role === 'human' ? 'justify-end' : 'justify-start'}`}
            >
              <div className={`message-bubble ${msg.role === 'human' ? 'user-message' : 'ai-message'}`}>
                {msg.content}
              </div>
            </div>
          ))}
          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* 底部输入区域 */}
      <div className="chat-input-container border-t border-slate-200 bg-white px-6 py-4">
        <div className="input-shell mx-auto flex w-full max-w-6xl items-center gap-3 rounded-2xl border border-slate-200 px-3 py-2">
          <FileUpload collectionName="t_major" onUploadingChange={setUploading} />
          <Input
            className="chat-input"
            variant="borderless"
            placeholder="上传的文档不超过2M，文件格式限制为：'pdf'。输入你的消息..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading || uploading}
            onPressEnter={handleSend}
          />
          <Button
            className="send-btn"
            type="primary"
            icon={<SendOutlined />}
            onClick={handleSend}
            loading={loading}
            disabled={uploading}
          >
            发送
          </Button>
        </div>
      </div>
    </main>
  );
};

export default Chat;
