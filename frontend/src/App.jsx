import {useCallback, useState} from "react";
import {message} from "antd";

import Header from './components/header/Header';
import Sider from './pages/chat/chat-sider/Sider';
import Chat from './pages/chat/Chat';
import './App.scss';


function App() {
  const [messages, setMessages] = useState([]);
  const [historyVersion, setHistoryVersion] = useState(0);

  // 点击历史会话时的处理
  const handleSessionClick = useCallback(async (messageId) => {
    try {
      const res = await fetch(`http://127.0.0.1:8000/history/${messageId}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);

      const data = await res.json();

      // 直接替换当前消息列表（无论是否有内容都覆盖）
      setMessages(data);
      // 通知 Sider 刷新
      setHistoryVersion((prev) => prev + 1);
    } catch (e) {
      console.error('加载历史会话失败:', e);
      message.error('加载历史会话失败');
    }
  }, []);

  const handleNewChat = useCallback(() => {
    if (!messages || messages.length === 0) {
      return false; // 消息为空，什么都不做
    }

    // 当前对话已在之前的 /chat 请求中逐条保存到数据库
    // 这里只需清空前端状态并通知 Sider 刷新
    setMessages([]);
    setHistoryVersion((prev) => prev + 1);
    return true;
  }, [messages]);

  return (
    <div className="flex h-screen w-screen flex-col">
      <Header />
      <div className="flex flex-1 min-h-0 overflow-hidden">
        <Sider
          historyVersion={historyVersion}
          onNewChat={handleNewChat}
          onSessionClick={handleSessionClick}  // 新增prop
        />
        <Chat messages={messages} setMessages={setMessages} />
      </div>
    </div>
  );
}

export default App;
