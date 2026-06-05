import { useEffect, useState } from 'react';
import { MessageOutlined, PlusOutlined } from '@ant-design/icons';
import { Button, message } from 'antd';
import './Sider.scss';

const Sider = ({ historyVersion, onNewChat, onSessionClick }) => {
  const [chatHistory, setChatHistory] = useState({});
  const [loading, setLoading] = useState(false);

  const sectionList = [
    { title: '今天', key: 'today' },
    { title: '昨天', key: 'yesterday' },
    { title: '前7天', key: 'last7Days' },
    { title: '更早', key: 'earlier' },
  ];

  // 获取历史会话数据
  useEffect(() => {
    let cancelled = false; // 防止竞态条件

    async function loadHistory() {
      // setLoading 放在异步函数内部，避免 effect 同步触发 setState
      setLoading(true);
      try {
        const res = await fetch('http://127.0.0.1:8000/history');
        if (!res.ok) throw new Error(`HTTP ${res.status}`);

        const data = await res.json();

        // 过滤掉没有数据的时间段
        const filteredData = {};
        sectionList.forEach(({ key }) => {
          if (data[key]?.length > 0) {
            // 返回新数组, 实现按时间顺序倒序显示
            filteredData[key] = data[key].toReversed();
          }
        });

        // 只在请求未被取消时更新状态
        if (!cancelled) {
          setChatHistory(filteredData);
        }
      } catch (e) {
        if (!cancelled) {
          console.error('获取历史会话失败:', e);
          message.error('加载历史会话失败');
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    // 显式忽略 Promise，同时保留注释说明原因
    void loadHistory();

    // cleanup：当 historyVersion 变化或组件卸载时，标记旧请求为已取消
    return () => {
      cancelled = true;
    };
  }, [historyVersion]); // 依赖 historyVersion

  const handleNewChat = async () => {
    const saved = await onNewChat?.();
    if (!saved) {
      // 如果没保存（比如消息为空）, 给用户一个轻量提示。也可以选择不提示, 静默处理
    }
  };

  return (
    <aside className="app-sider w-[180px] shrink-0 flex flex-col h-full">
      <div className="new-chat-container p-3">
        <Button
          className="new-chat-btn"
          type="primary"
          icon={<PlusOutlined />}
          block
          onClick={handleNewChat}
        >
          新建对话
        </Button>
      </div>

      <div className="history-list px-2 pb-3 overflow-y-auto flex-1">
        {sectionList.map((section) => {
          const items = chatHistory[section.key];
          // 核心需求：某时间段无数据则不显示
          if (!items || items.length === 0) return null;

          return (
            <div key={section.key} className="history-group mb-4">
              <h4 className="list-title mb-2 px-2 text-xs text-slate-500 font-medium">
                {section.title}
              </h4>
              <ul className="space-y-1">
                {items.map((item, index) => (
                  <li
                    key={`${section.key}-${index}`}
                    className="history-item flex items-center gap-1.5 rounded-md px-2 py-2 text-sm hover:bg-slate-100 cursor-pointer transition-colors truncate"
                    title={item.title}
                    onClick={() => onSessionClick?.(item.id)}
                  >
                    <MessageOutlined className="text-[12px] text-sky-500 shrink-0" />
                    <span className="truncate">{item.title}</span>
                  </li>
                ))}
              </ul>
            </div>
          );
        })}

        {!loading && Object.keys(chatHistory).length === 0 && (
          <div className="text-center text-xs text-slate-400 mt-10">暂无历史会话</div>
        )}
      </div>
    </aside>
  );
};

export default Sider;
