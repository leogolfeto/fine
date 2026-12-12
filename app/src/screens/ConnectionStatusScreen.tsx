import {
  Nunito_400Regular,
  Nunito_500Medium,
  Nunito_700Bold,
  useFonts,
} from '@expo-google-fonts/nunito';
import { StyleSheet, Text, View } from 'react-native';

import { type ServerTimeStream, useServerTimeStream } from '../hooks/useServerTimeStream';
import { colors, radius, spacing, typography } from '../theme';

function StatusCard({ status, lastServerTime }: ServerTimeStream) {
  const connected = status === 'connected';
  return (
    <View style={styles.card}>
      <Text style={styles.eyebrow}>Conexão com a API</Text>
      <Text style={[styles.status, connected ? styles.connected : styles.disconnected]}>
        {connected ? 'conectado' : 'desconectado'}
      </Text>
      {lastServerTime && (
        <Text style={styles.time}>
          Último horário do servidor: {lastServerTime.toLocaleTimeString()}
        </Text>
      )}
    </View>
  );
}

export function ConnectionStatusScreen() {
  const [fontsLoaded] = useFonts({ Nunito_400Regular, Nunito_500Medium, Nunito_700Bold });
  const stream = useServerTimeStream();

  return <View style={styles.container}>{fontsLoaded && <StatusCard {...stream} />}</View>;
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.surface1,
    alignItems: 'center',
    justifyContent: 'center',
    padding: spacing.lg,
  },
  card: {
    backgroundColor: colors.surface2,
    borderRadius: radius.lg,
    padding: spacing.lg,
    gap: spacing.sm,
    alignItems: 'center',
  },
  eyebrow: { ...typography.eyebrow, color: colors.inkFaint },
  status: { ...typography.headingSm },
  connected: { color: colors.gumdropBlue },
  disconnected: { color: colors.inkMuted },
  time: { ...typography.bodyMd, color: colors.ink },
});
