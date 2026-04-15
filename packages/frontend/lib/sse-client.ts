import { flushSync } from 'react-dom';
import type { SSEEvent, ConnectionStatus } from '@/lib/types';

type Dispatch = (event: SSEEvent | { type: 'CONNECTION_STATUS'; status: ConnectionStatus }) => void;

const MAX_RETRIES = 5;
const BASE_DELAY_MS = 1000;

export function connectSSE(reportId: string, dispatch: Dispatch): () => void {
  let eventSource: EventSource | null = null;
  let retryCount = 0;
  let closed = false;
  let completed = false;

  function open() {
    if (closed) return;

    const url = `/api/v1/validate/${reportId}/stream`;
    eventSource = new EventSource(url);

    eventSource.onopen = () => {
      retryCount = 0;
      dispatch({ type: 'CONNECTION_STATUS', status: 'streaming' });
    };

    eventSource.onmessage = (event) => {
      try {
        const data: SSEEvent = JSON.parse(event.data);

        // flushSync forces React to render immediately for each SSE event,
        // preventing React 18 automatic batching from collapsing a burst of
        // check_complete events into a single render (which kills progress animation)
        flushSync(() => dispatch(data));

        if (data.type === 'validation_complete' || data.type === 'pipeline_error') {
          completed = true;
          closed = true;
          eventSource?.close();
          eventSource = null;
        }
      } catch {
        // Ignore malformed messages
      }
    };

    eventSource.onerror = () => {
      eventSource?.close();
      eventSource = null;

      // Stream closed after validation_complete — this is normal, don't retry
      if (closed || completed) return;

      if (retryCount < MAX_RETRIES) {
        const delay = BASE_DELAY_MS * Math.pow(2, retryCount);
        retryCount++;
        dispatch({ type: 'CONNECTION_STATUS', status: 'connecting' });
        setTimeout(open, delay);
      } else {
        dispatch({ type: 'CONNECTION_STATUS', status: 'error' });
      }
    };
  }

  dispatch({ type: 'CONNECTION_STATUS', status: 'connecting' });
  open();

  return () => {
    closed = true;
    eventSource?.close();
    eventSource = null;
  };
}
