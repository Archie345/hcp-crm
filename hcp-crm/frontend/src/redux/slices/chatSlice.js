import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api/client';

export const sendChatMessage = createAsyncThunk('chat/send', async ({ sessionId, message }) => {
  const res = await api.post('/chat', { session_id: sessionId, message });
  return res.data.reply;
});

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    sessionId: `session-${Date.now()}`,
    messages: [],
    status: 'idle',
  },
  reducers: {
    addUserMessage(state, action) {
      state.messages.push({ role: 'user', content: action.payload });
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.status = 'thinking';
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.status = 'idle';
        state.messages.push({ role: 'agent', content: action.payload });
      })
      .addCase(sendChatMessage.rejected, (state) => {
        state.status = 'error';
      });
  },
});

export const { addUserMessage } = chatSlice.actions;
export default chatSlice.reducer;
