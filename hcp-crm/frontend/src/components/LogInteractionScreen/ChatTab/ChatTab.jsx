import { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { sendChatMessage, addUserMessage } from '../../../redux/slices/chatSlice';

export default function ChatTab() {
  const [input, setInput] = useState('');
  const { sessionId, messages, status } = useSelector((s) => s.chat);
  const dispatch = useDispatch();

  const send = () => {
    if (!input.trim()) return;
    dispatch(addUserMessage(input));
    dispatch(sendChatMessage({ sessionId, message: input }));
    setInput('');
  };

  return (
    <div>
      <div
        style={{
          border: '1px solid #ddd',
          borderRadius: 8,
          padding: 12,
          minHeight: 300,
          marginBottom: 12,
        }}
      >
        {messages.map((m, i) => (
          <div key={i} style={{ textAlign: m.role === 'user' ? 'right' : 'left', margin: '8px 0' }}>
            <span
              style={{
                display: 'inline-block',
                padding: '8px 12px',
                borderRadius: 8,
                background: m.role === 'user' ? '#DCF0FF' : '#F0F0F0',
              }}
            >
              {m.content}
            </span>
          </div>
        ))}
        {status === 'thinking' && <div>Assistant is thinking...</div>}
      </div>
      <div style={{ display: 'flex', gap: 8 }}>
        <input
          style={{ flex: 1 }}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && send()}
          placeholder="e.g. Visited Dr. Mehta today, discussed Cardiozin..."
        />
        <button onClick={send}>Send</button>
      </div>
    </div>
  );
}
