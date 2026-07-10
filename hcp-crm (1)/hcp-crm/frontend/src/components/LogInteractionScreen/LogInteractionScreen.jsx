import { useSelector, useDispatch } from 'react-redux';
import { setActiveTab } from '../../redux/slices/uiSlice';
import FormTab from './FormTab/FormTab';
import ChatTab from './ChatTab/ChatTab';

export default function LogInteractionScreen() {
  const activeTab = useSelector((s) => s.ui.activeTab);
  const dispatch = useDispatch();

  return (
    <div style={{ fontFamily: 'Inter, sans-serif', maxWidth: 640, margin: '0 auto', padding: 24 }}>
      <h2>Log Interaction</h2>
      <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
        <button
          onClick={() => dispatch(setActiveTab('form'))}
          style={{ fontWeight: activeTab === 'form' ? 700 : 400 }}
        >
          Structured Form
        </button>
        <button
          onClick={() => dispatch(setActiveTab('chat'))}
          style={{ fontWeight: activeTab === 'chat' ? 700 : 400 }}
        >
          Chat with Assistant
        </button>
      </div>
      {activeTab === 'form' ? <FormTab /> : <ChatTab />}
    </div>
  );
}
