import React, { useState } from 'react';
import { Alert, ScrollView, StyleSheet, View } from 'react-native';
import {
  Button,
  HelperText,
  SegmentedButtons,
  Text,
  TextInput,
  useTheme,
} from 'react-native-paper';
import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { registerUser, storeUserId, UserType } from '../api/client';
import { useUser } from '../context/UserContext';
import { RootStackParamList } from '../navigation/types';

type Props = NativeStackScreenProps<RootStackParamList, 'Register'>;

export default function RegisterScreen({ navigation }: Props) {
  const theme = useTheme();
  const { setUser } = useUser();

  const [email, setEmail] = useState('');
  const [companyName, setCompanyName] = useState('');
  const [userType, setUserType] = useState<UserType>('buyer');
  const [description, setDescription] = useState('');
  const [loading, setLoading] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});

  const validate = () => {
    const next: Record<string, string> = {};
    if (!email.trim()) {
      next.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(email)) {
      next.email = 'Enter a valid email';
    }
    if (!companyName.trim()) {
      next.companyName = 'Company name is required';
    }
    return next;
  };

  const handleSubmit = async () => {
    const validationErrors = validate();
    if (Object.keys(validationErrors).length > 0) {
      setErrors(validationErrors);
      return;
    }
    setErrors({});
    setLoading(true);

    try {
      const { data } = await registerUser({
        email: email.trim(),
        company_name: companyName.trim(),
        user_type: userType,
        description: description.trim() || undefined,
      });

      await storeUserId(data.user_id);

      setUser({
        userId: data.user_id,
        userType,
        companyName: companyName.trim(),
        email: email.trim(),
        description: description.trim() || null,
      });

      navigation.reset({ index: 0, routes: [{ name: 'Main' }] });
    } catch (err: any) {
      const status = err?.response?.status;
      const detail = err?.response?.data?.detail;

      if (status === 409) {
        setErrors({ email: 'This email is already registered' });
      } else {
        Alert.alert(
          'Registration Failed',
          detail ?? 'Could not connect to the server. Please try again.',
        );
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScrollView
      contentContainerStyle={styles.container}
      keyboardShouldPersistTaps="handled"
    >
      <Text variant="headlineMedium" style={styles.title}>
        Join Vyapari
      </Text>
      <Text
        variant="bodyMedium"
        style={[styles.subtitle, { color: theme.colors.onSurfaceVariant }]}
      >
        Connect with the right business partners
      </Text>

      <TextInput
        label="Email"
        value={email}
        onChangeText={(v) => {
          setEmail(v);
          if (errors.email) setErrors((e) => ({ ...e, email: '' }));
        }}
        mode="outlined"
        keyboardType="email-address"
        autoCapitalize="none"
        style={styles.input}
        error={!!errors.email}
      />
      <HelperText type="error" visible={!!errors.email}>
        {errors.email}
      </HelperText>

      <TextInput
        label="Company Name"
        value={companyName}
        onChangeText={(v) => {
          setCompanyName(v);
          if (errors.companyName) setErrors((e) => ({ ...e, companyName: '' }));
        }}
        mode="outlined"
        style={styles.input}
        error={!!errors.companyName}
      />
      <HelperText type="error" visible={!!errors.companyName}>
        {errors.companyName}
      </HelperText>

      <Text variant="labelLarge" style={styles.sectionLabel}>
        I am a...
      </Text>
      <SegmentedButtons
        value={userType}
        onValueChange={(val) => setUserType(val as UserType)}
        buttons={[
          { value: 'buyer', label: 'Buyer' },
          { value: 'supplier', label: 'Supplier' },
        ]}
        style={styles.segmented}
      />

      <TextInput
        label="Description (optional)"
        value={description}
        onChangeText={setDescription}
        mode="outlined"
        multiline
        numberOfLines={4}
        style={styles.input}
      />

      <Button
        mode="contained"
        onPress={handleSubmit}
        loading={loading}
        disabled={loading}
        style={styles.button}
        contentStyle={styles.buttonContent}
      >
        Register & Find Matches
      </Button>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    padding: 24,
    paddingTop: 48,
  },
  title: {
    fontWeight: '700',
    marginBottom: 4,
  },
  subtitle: {
    marginBottom: 28,
  },
  input: {
    marginBottom: 2,
  },
  sectionLabel: {
    marginTop: 8,
    marginBottom: 8,
  },
  segmented: {
    marginBottom: 16,
  },
  button: {
    marginTop: 24,
    borderRadius: 8,
  },
  buttonContent: {
    paddingVertical: 6,
  },
});
