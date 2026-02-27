import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { StatusBar } from 'expo-status-bar';
import { MD3LightTheme, PaperProvider } from 'react-native-paper';
import { UserProvider } from './src/context/UserContext';
import { RootStackParamList } from './src/navigation/types';
import TabNavigator from './src/navigation/TabNavigator';
import RegisterScreen from './src/screens/RegisterScreen';
import EmailApprovalScreen from './src/screens/EmailApprovalScreen';
import NegotiationScreen from './src/screens/NegotiationScreen';

const Stack = createNativeStackNavigator<RootStackParamList>();

const theme = {
  ...MD3LightTheme,
  colors: {
    ...MD3LightTheme.colors,
    primary: '#6366F1',
    primaryContainer: '#EEF2FF',
    secondary: '#8B5CF6',
    secondaryContainer: '#F3EFFE',
  },
};

export default function App() {
  return (
    <UserProvider>
      <PaperProvider theme={theme}>
        <NavigationContainer>
          <StatusBar style="light" />
          <Stack.Navigator
            initialRouteName="Register"
            screenOptions={{
              headerStyle: { backgroundColor: '#6366F1' },
              headerTintColor: '#fff',
              headerTitleStyle: { fontWeight: '600' },
            }}
          >
            {/* Auth */}
            <Stack.Screen
              name="Register"
              component={RegisterScreen}
              options={{ headerShown: false }}
            />

            {/* Main app — tab navigator lives here */}
            <Stack.Screen
              name="Main"
              component={TabNavigator}
              options={{ headerShown: false }}
            />

            {/* Full-screen flows that sit above the tab bar */}
            <Stack.Screen
              name="EmailApproval"
              component={EmailApprovalScreen}
              options={{ title: 'Review Email' }}
            />
            <Stack.Screen
              name="Negotiation"
              component={NegotiationScreen}
              options={{ title: 'Negotiate Deal' }}
            />
          </Stack.Navigator>
        </NavigationContainer>
      </PaperProvider>
    </UserProvider>
  );
}
