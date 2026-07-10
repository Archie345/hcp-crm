import { useSelector, useDispatch } from 'react-redux';
import {
  updateDraft,
  submitInteraction,
  resetDraft,
} from '../../../redux/slices/interactionsSlice';

export default function FormTab() {
  const draft = useSelector((s) => s.interactions.draft);
  const status = useSelector((s) => s.interactions.status);
  const dispatch = useDispatch();

  const handleChange = (field, value) => dispatch(updateDraft({ [field]: value }));

  const handleSubmit = (e) => {
    e.preventDefault();
    dispatch(submitInteraction(draft)).then(() => dispatch(resetDraft()));
  };

  return (
    <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
      <label>
        HCP ID
        <input
          type="number"
          value={draft.hcp_id || ''}
          onChange={(e) => handleChange('hcp_id', +e.target.value)}
        />
      </label>
      <label>
        Interaction Type
        <select
          value={draft.interaction_type}
          onChange={(e) => handleChange('interaction_type', e.target.value)}
        >
          <option value="visit">Visit</option>
          <option value="call">Call</option>
          <option value="email">Email</option>
          <option value="virtual">Virtual</option>
        </select>
      </label>
      <label>
        Date
        <input type="date" value={draft.date} onChange={(e) => handleChange('date', e.target.value)} />
      </label>
      <label>
        Discussion Points
        <textarea
          rows={4}
          value={draft.key_discussion_points}
          onChange={(e) => handleChange('key_discussion_points', e.target.value)}
        />
      </label>
      <label>
        <input
          type="checkbox"
          checked={draft.follow_up_required}
          onChange={(e) => handleChange('follow_up_required', e.target.checked)}
        />
        Follow-up required
      </label>
      <button type="submit" disabled={status === 'saving'}>
        {status === 'saving' ? 'Saving...' : 'Save Interaction'}
      </button>
    </form>
  );
}
