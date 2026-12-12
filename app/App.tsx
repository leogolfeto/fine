import { StatusBar } from 'expo-status-bar';

import { ConnectionStatusScreen } from './src/screens/ConnectionStatusScreen';

export default function App() {
  return (
    <>
      <ConnectionStatusScreen />
      <StatusBar style="dark" />
    </>
  );
}
