import React, { useCallback, useEffect, useState } from 'react';
import { Alert, RefreshControl, ScrollView, StyleSheet, View } from 'react-native';
import {
  ActivityIndicator,
  Button,
  Card,
  Chip,
  Divider,
  Surface,
  Text,
  useTheme,
} from 'react-native-paper';
import { useNavigation } from '@react-navigation/native';
import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { findMatches, listEmailDrafts, MatchResult } from '../api/client';
import { useUser } from '../context/UserContext';
import { RootStackParamList } from '../navigation/types';

type NavProp = NativeStackNavigationProp<RootStackParamList>;

interface DashboardStats {
  matchCount: number;
  pendingApprovals: number;
}

export default function DashboardScreen() {
  const { user } = useUser();
  const theme = useTheme();
  const navigation = useNavigation<NavProp>();

  const [stats, setStats] = useState<DashboardStats>({ matchCount: 0, pendingApprovals: 0 });
  const [recentMatches, setRecentMatches] = useState<MatchResult[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const loadDashboard = useCallback(async () => {
    if (!user) return;
    try {
      const [matchesRes, draftsRes] = await Promise.allSettled([
        findMatches(user.userId),
        listEmailDrafts({ approved: false, sent: false, limit: 50 }),
      ]);

      const matches =
        matchesRes.status === 'fulfilled' ? matchesRes.value.data.matches : [];
      const pendingCount =
        draftsRes.status === 'fulfilled' ? draftsRes.value.data.length : 0;

      setRecentMatches(matches.slice(0, 3));
      setStats({ matchCount: matches.length, pendingApprovals: pendingCount });
    } catch {
      // Non-fatal — dashboard still renders
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, [user]);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const onRefresh = () => {
    setRefreshing(true);
    loadDashboard();
  };

  const goToMatches = () => navigation.navigate('Main', { screen: 'Matches' });
  const goToProfile = () => navigation.navigate('Main', { screen: 'Profile' });

  const scoreColor = (score: number) => {
    if (score >= 0.75) return theme.colors.primary;
    if (score >= 0.5) return '#F59E0B';
    return theme.colors.onSurfaceVariant;
  };

  if (loading) {
    return (
      <View style={styles.centered}>
        <ActivityIndicator size="large" />
      </View>
    );
  }

  const userTypeLabel = user?.userType === 'buyer' ? 'Buyer' : 'Supplier';

  return (
    <ScrollView
      contentContainerStyle={styles.container}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }
    >
      {/* Welcome banner */}
      <Surface
        style={[styles.welcomeBanner, { backgroundColor: theme.colors.primary }]}
        elevation={2}
      >
        <View style={styles.welcomeRow}>
          <View style={{ flex: 1 }}>
            <Text variant="labelMedium" style={styles.welcomeGreeting}>
              Welcome back
            </Text>
            <Text variant="headlineSmall" style={styles.welcomeName} numberOfLines={1}>
              {user?.companyName ?? 'Your Company'}
            </Text>
          </View>
          <Chip
            compact
            style={styles.userTypeChip}
            textStyle={styles.userTypeChipText}
          >
            {userTypeLabel}
          </Chip>
        </View>
        <Text variant="bodySmall" style={styles.welcomeEmail}>
          {user?.email}
        </Text>
      </Surface>

      {/* Stats row */}
      <View style={styles.statsRow}>
        <Surface
          style={[styles.statCard, { borderColor: theme.colors.outlineVariant }]}
          elevation={1}
        >
          <Text
            variant="displaySmall"
            style={[styles.statNumber, { color: theme.colors.primary }]}
          >
            {stats.matchCount}
          </Text>
          <Text
            variant="labelMedium"
            style={[styles.statLabel, { color: theme.colors.onSurfaceVariant }]}
          >
            Matches Found
          </Text>
        </Surface>

        <Surface
          style={[styles.statCard, { borderColor: theme.colors.outlineVariant }]}
          elevation={1}
        >
          <Text
            variant="displaySmall"
            style={[
              styles.statNumber,
              {
                color:
                  stats.pendingApprovals > 0
                    ? '#F59E0B'
                    : theme.colors.onSurfaceVariant,
              },
            ]}
          >
            {stats.pendingApprovals}
          </Text>
          <Text
            variant="labelMedium"
            style={[styles.statLabel, { color: theme.colors.onSurfaceVariant }]}
          >
            Pending Approvals
          </Text>
        </Surface>
      </View>

      {/* Quick actions */}
      <Text variant="titleSmall" style={styles.sectionTitle}>
        Quick Actions
      </Text>
      <View style={styles.actionsRow}>
        <Button
          mode="contained"
          icon="magnify"
          onPress={goToMatches}
          style={styles.actionButton}
          contentStyle={styles.actionButtonContent}
        >
          Find Matches
        </Button>
        <Button
          mode="outlined"
          icon="account"
          onPress={goToProfile}
          style={styles.actionButton}
          contentStyle={styles.actionButtonContent}
        >
          My Profile
        </Button>
      </View>

      {/* Recent matches */}
      <View style={styles.sectionHeader}>
        <Text variant="titleSmall" style={styles.sectionTitle}>
          Recent Matches
        </Text>
        {recentMatches.length > 0 && (
          <Button
            mode="text"
            compact
            onPress={goToMatches}
            labelStyle={styles.viewAllLabel}
          >
            View All
          </Button>
        )}
      </View>

      {recentMatches.length === 0 ? (
        <Surface
          style={[styles.emptyCard, { borderColor: theme.colors.outlineVariant }]}
          elevation={0}
        >
          <Text
            variant="bodyMedium"
            style={[styles.emptyText, { color: theme.colors.onSurfaceVariant }]}
          >
            No matches yet. Head to the Matches tab to find partners.
          </Text>
          <Button
            mode="contained"
            icon="magnify"
            onPress={goToMatches}
            style={styles.emptyButton}
          >
            Find Matches
          </Button>
        </Surface>
      ) : (
        <Card style={styles.recentCard} mode="outlined">
          {recentMatches.map((match, index) => (
            <React.Fragment key={match.user_id}>
              <View style={styles.recentRow}>
                <Text
                  variant="titleSmall"
                  style={styles.recentCompany}
                  numberOfLines={1}
                >
                  {match.company_name}
                </Text>
                <Chip
                  compact
                  style={[
                    styles.scoreChip,
                    { borderColor: scoreColor(match.match_score) },
                  ]}
                  textStyle={{
                    color: scoreColor(match.match_score),
                    fontWeight: '700',
                    fontSize: 12,
                  }}
                >
                  {Math.round(match.match_score * 100)}%
                </Chip>
              </View>
              {index < recentMatches.length - 1 && <Divider />}
            </React.Fragment>
          ))}
          <Divider />
          <Button
            mode="text"
            icon="arrow-right"
            contentStyle={styles.viewMatchesContent}
            onPress={goToMatches}
            style={styles.viewMatchesButton}
          >
            View all {stats.matchCount} matches
          </Button>
        </Card>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    padding: 16,
    paddingBottom: 32,
  },
  centered: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  welcomeBanner: {
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
  },
  welcomeRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    marginBottom: 6,
  },
  welcomeGreeting: {
    color: 'rgba(255,255,255,0.75)',
    marginBottom: 2,
  },
  welcomeName: {
    color: '#FFFFFF',
    fontWeight: '700',
  },
  welcomeEmail: {
    color: 'rgba(255,255,255,0.65)',
  },
  userTypeChip: {
    backgroundColor: 'rgba(255,255,255,0.2)',
  },
  userTypeChipText: {
    color: '#FFFFFF',
    fontWeight: '600',
  },
  statsRow: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 20,
  },
  statCard: {
    flex: 1,
    borderRadius: 12,
    borderWidth: 1,
    padding: 16,
    alignItems: 'center',
  },
  statNumber: {
    fontWeight: '800',
    lineHeight: 48,
  },
  statLabel: {
    textAlign: 'center',
    marginTop: 2,
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  sectionTitle: {
    fontWeight: '700',
    marginBottom: 10,
  },
  viewAllLabel: {
    fontSize: 13,
  },
  actionsRow: {
    flexDirection: 'row',
    gap: 10,
    marginBottom: 24,
  },
  actionButton: {
    flex: 1,
    borderRadius: 8,
  },
  actionButtonContent: {
    paddingVertical: 4,
  },
  emptyCard: {
    borderRadius: 12,
    borderWidth: 1,
    padding: 24,
    alignItems: 'center',
  },
  emptyText: {
    textAlign: 'center',
    marginBottom: 16,
    lineHeight: 20,
  },
  emptyButton: {
    borderRadius: 8,
  },
  recentCard: {
    borderRadius: 12,
    overflow: 'hidden',
  },
  recentRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingVertical: 14,
  },
  recentCompany: {
    fontWeight: '600',
    flex: 1,
    marginRight: 8,
  },
  scoreChip: {
    borderWidth: 1,
    backgroundColor: 'transparent',
    height: 26,
  },
  viewMatchesButton: {
    borderRadius: 0,
  },
  viewMatchesContent: {
    flexDirection: 'row-reverse',
  },
});
