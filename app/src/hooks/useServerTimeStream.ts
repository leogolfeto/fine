import { useEffect, useRef, useState } from 'react';
import { AppState } from 'react-native';

import { StatusStream } from '../services/StatusStream';

export type ConnectionStatus = 'connected' | 'disconnected';

export type ServerTimeStream = {
  status: ConnectionStatus;
  lastServerTime: Date | null;
};

function newest(current: Date | null, incoming: Date): Date {
  return current && current > incoming ? current : incoming;
}

export function useServerTimeStream(): ServerTimeStream {
  const [status, setStatus] = useState<ConnectionStatus>('disconnected');
  const [lastServerTime, setLastServerTime] = useState<Date | null>(null);
  const statusRef = useRef<ConnectionStatus>('disconnected');

  useEffect(() => {
    const update = (next: ConnectionStatus) => {
      statusRef.current = next;
      setStatus(next);
    };
    const stream = new StatusStream({
      onConnected: () => update('connected'),
      onDisconnected: () => update('disconnected'),
      onServerTime: (time) => setLastServerTime((current) => newest(current, time)),
    });
    stream.start();
    const subscription = AppState.addEventListener('change', (state) => {
      if (state === 'active' && statusRef.current === 'disconnected') stream.reconnectNow();
    });
    return () => {
      subscription.remove();
      stream.stop();
    };
  }, []);

  return { status, lastServerTime };
}
