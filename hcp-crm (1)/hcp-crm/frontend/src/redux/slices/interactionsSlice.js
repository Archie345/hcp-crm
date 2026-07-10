import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api/client';

export const submitInteraction = createAsyncThunk('interactions/submit', async (payload) => {
  const res = await api.post('/interactions', payload);
  return res.data;
});

const initialState = {
  draft: {
    hcp_id: null,
    interaction_type: 'visit',
    date: new Date().toISOString().slice(0, 10),
    products_discussed: [],
    key_discussion_points: '',
    follow_up_required: false,
    source: 'form',
  },
  status: 'idle',
  lastSaved: null,
};

const interactionsSlice = createSlice({
  name: 'interactions',
  initialState,
  reducers: {
    updateDraft(state, action) {
      state.draft = { ...state.draft, ...action.payload };
    },
    resetDraft(state) {
      state.draft = initialState.draft;
    },
    setDraftFromAgent(state, action) {
      state.draft = { ...state.draft, ...action.payload, source: 'chat' };
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(submitInteraction.pending, (state) => {
        state.status = 'saving';
      })
      .addCase(submitInteraction.fulfilled, (state, action) => {
        state.status = 'saved';
        state.lastSaved = action.payload;
      })
      .addCase(submitInteraction.rejected, (state) => {
        state.status = 'error';
      });
  },
});

export const { updateDraft, resetDraft, setDraftFromAgent } = interactionsSlice.actions;
export default interactionsSlice.reducer;
