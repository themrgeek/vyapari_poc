import React, { useCallback, useEffect, useState } from 'react';
import { Alert, ScrollView, StyleSheet, View } from 'react-native';
import {
  ActivityIndicator,
  Button,
  Card,
  Chip,
  Divider,
  Icon,
  Surface,
  Text,
  useTheme,
} from 'react-native-paper';
import { useNavigation } from '@react-navigation/native';
import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { clearUserId, getUser, UserResponse } from '../api/client';
import { useUser } from '../context/UserContext';
import { RootStackParamList } from '../navigation/types';

type NavProp = NativeStackNavigationProp<RootStackParamList>;

interface InfoRowProps {
  icon: string;
  label: string;
  value: string | null | undefined;
}

function InfoRow({ icon, label, value }: InfoRowProps) {
  const theme = useTheme();
  return (
    <View style={styles.infoRow}>
      <View
        style={[styles.infoIcon, { backgroundColor: theme.colors.primaryContainer }]}
      >
        <Icon source={icon} size={18} color={theme.colors.primary} />
      </View>
      <View style={styles.infoText}>
        <Text variant="labelSmall" style={{ color: theme.colors.onSurfaceVariant }}>
          {label}
        </Text>
        <Text variant="bodyMedium" style={styles.infoValue}>
          {value || '—'}
        </Text>
      </View>
    </View>
  );
}

export default function ProfileScreen() {
  const { user, setUser } = useUser();
  const theme = useTheme();
  const navigation = useNavigation<NavProp>();

  const [profile, setProfile] = useState<UserResponse | null>(null);
  const [loading, setLoading] = useState(true);

  const loadProfile = useCallback(async () => {
    if (!user) return;
    setLoading(true);
    try {
      const { data } = await getUser(user.userId);
      setProfile(data);
    } catch {
      // Fall back to context data
    } finally {
      setLoading(false);
    }
  }, [user]);

  useEffect(() => {
    loadProfile();
  }, [loadProfile]);

  const handleLogout = () => {
    Alert.alert(
      'Log Out',
      'You will be returned to the registration screen.',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Log Out',
          style: 'destructive',
          onPress: async () => {
            await clearUserId();
            setUser(null);
            navigation.reset({ index: 0, routes: [{ name: 'Register' }] });
          },
        },
      ],
    );
  };

  const userTypeLabel =
    (user?.userType ?? profile?.user_type) === 'buyer' ? 'Buyer' : 'Supplier';

  const joinedDate = profile?.created_at
    ? new Date(profile.created_at).toLocaleDateString('en-IN', {
        day: 'numeric',
        month: 'long',
        year: 'numeric',
      })
    : null;

  if (loading) {
    return (
      <View style={styles.centered}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={styles.container}>
      {/* Avatar + name block */}
      <Surface
        style={[styles.avatarCard, { backgroundColor: theme.colors.primary }]}
        elevation={2}
      >
        <View style={styles.avatarCircle}>
          <Text variant="headlineMedium" style={styles.avatarInitial}>
            {(user?.companyName ?? 'U')[0].toUpperCase()}
          </Text>
        </View>
        <Text variant="titleLarge" style={styles.avatarName}>
          {user?.companyName ?? profile?.company_name}
        </Text>
        <Chip compact style={styles.avatarChip} textStyle={styles.avatarChipText}>
          {userTypeLabel}
        </Chip>
      </Surface>

      {/* Info card */}
      <Card style={styles.infoCard} mode="outlined">
        <Card.Content style={styles.infoCardContent}>
          <Text
            variant="labelLarge"
            style={[styles.infoSectionLabel, { color: theme.colors.onSurfaceVariant }]}
          >
            ACCOUNT DETAILS
          </Text>

          <InfoRow
            icon="email-outline"
            label="Email"
            value={user?.email ?? profile?.email}
          />
          <Divider style={styles.rowDivider} />
          <InfoRow
            icon="domain"
            label="Company"
            value={user?.companyName ?? profile?.company_name}
          />
          <Divider style={styles.rowDivider} />
          <InfoRow icon="tag-outline" label="Type" value={userTypeLabel} />
          {(user?.description ?? profile?.description) && (
            <>
              <Divider style={styles.rowDivider} />
              <InfoRow
                icon="text-box-outline"
                label="Description"
                value={user?.description ?? profile?.description}
              />
            </>
          )}
          {joinedDate && (
            <>
              <Divider style={styles.rowDivider} />
              <InfoRow
                icon="calendar-outline"
                label="Member Since"
                value={joinedDate}
              />
            </>
          )}
        </Card.Content>
      </Card>

      {/* Actions */}
      <View style={styles.actions}>
        <Button
          mode="outlined"
          icon="refresh"
          onPress={loadProfile}
          style={styles.actionButton}
        >
          Refresh Profile
        </Button>
        <Button
          mode="contained"
          icon="magnify"
          onPress={() => navigation.navigate('Main', { screen: 'Matches' })}
          style={styles.actionButton}
        >
          Find Matches
        </Button>
        <Button
          mode="outlined"
          icon="logout"
          onPress={handleLogout}
          style={[styles.actionButton, styles.logoutButton]}
          textColor={theme.colors.error}
        >
          Log Out
        </Button>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    padding: 16,
    paddingBottom: 40,
  },
  centered: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  avatarCard: {
    borderRadius: 16,
    padding: 24,
    alignItems: 'center',
    marginBottom: 16,
  },
  avatarCircle: {
    width: 72,
    height: 72,
    borderRadius: 36,
    backgroundColor: 'rgba(255,255,255,0.25)',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 12,
  },
  avatarInitial: {
    color: '#FFFFFF',
    fontWeight: '800',
  },
  avatarName: {
    color: '#FFFFFF',
    fontWeight: '700',
    marginBottom: 8,
    textAlign: 'center',
  },
  avatarChip: {
    backgroundColor: 'rgba(255,255,255,0.2)',
  },
  avatarChipText: {
    color: '#FFFFFF',
    fontWeight: '600',
  },
  infoCard: {
    borderRadius: 12,
    marginBottom: 20,
  },
  infoCardContent: {
    paddingHorizontal: 0,
    paddingVertical: 0,
  },
  infoSectionLabel: {
    letterSpacing: 0.8,
    paddingHorizontal: 16,
    paddingTop: 14,
    paddingBottom: 10,
  },
  infoRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 12,
  },
  infoIcon: {
    width: 36,
    height: 36,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 12,
  },
  infoText: {
    flex: 1,
  },
  infoValue: {
    fontWeight: '500',
    marginTop: 1,
  },
  rowDivider: {
    marginHorizontal: 16,
  },
  actions: {
    gap: 10,
  },
  actionButton: {
    borderRadius: 8,
  },
  logoutButton: {
    marginTop: 6,
    borderColor: '#EF4444',
  },
});
