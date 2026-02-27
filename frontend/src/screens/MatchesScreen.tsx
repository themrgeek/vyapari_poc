import React, { useCallback, useEffect, useState } from 'react';
import { Alert, FlatList, StyleSheet, View } from 'react-native';
import {
  ActivityIndicator,
  Banner,
  Button,
  Card,
  Chip,
  Text,
  useTheme,
} from 'react-native-paper';
import { useNavigation } from '@react-navigation/native';
import { NativeStackNavigationProp } from '@react-navigation/native-stack';
import {
  createMatchRecord,
  findMatches,
  generateEmail,
  MatchResult,
} from '../api/client';
import { useUser } from '../context/UserContext';
import { RootStackParamList } from '../navigation/types';

type ConnectState = 'idle' | 'creating_match' | 'generating_email';

export default function MatchesScreen() {
  const navigation = useNavigation<NativeStackNavigationProp<RootStackParamList>>();
  const { user } = useUser();
  const theme = useTheme();

  const [matches, setMatches] = useState<MatchResult[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(false);
  const [connectingId, setConnectingId] = useState<string | null>(null);
  const [connectState, setConnectState] = useState<ConnectState>('idle');

  const loadMatches = useCallback(async () => {
    if (!user) return;
    setLoading(true);
    setLoadError(false);
    try {
      const { data } = await findMatches(user.userId);
      setMatches(data.matches);
    } catch {
      setLoadError(true);
    } finally {
      setLoading(false);
    }
  }, [user]);

  useEffect(() => {
    loadMatches();
  }, [loadMatches]);

  const handleConnect = async (match: MatchResult) => {
    if (!user) return;
    setConnectingId(match.user_id);
    setConnectState('creating_match');

    try {
      const buyerId = user.userType === 'buyer' ? user.userId : match.user_id;
      const supplierId = user.userType === 'supplier' ? user.userId : match.user_id;

      const { data: matchRecord } = await createMatchRecord({
        buyer_id: buyerId,
        supplier_id: supplierId,
        match_score: match.match_score,
      });

      setConnectState('generating_email');

      const { data: emailData } = await generateEmail(matchRecord.id);

      navigation.navigate('EmailApproval', {
        matchId: emailData.match_id,
        content: emailData.content,
        buyerCompany: emailData.buyer_company,
        supplierCompany: emailData.supplier_company,
        source: emailData.source,
      });
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      Alert.alert(
        'Connection Failed',
        detail ?? 'Something went wrong. Please try again.',
      );
    } finally {
      setConnectingId(null);
      setConnectState('idle');
    }
  };

  const connectLabel = (id: string) => {
    if (connectingId !== id) return 'Connect';
    if (connectState === 'creating_match') return 'Matching…';
    if (connectState === 'generating_email') return 'Drafting…';
    return 'Connect';
  };

  const scoreColor = (score: number) => {
    if (score >= 0.75) return theme.colors.primary;
    if (score >= 0.5) return '#F59E0B';
    return theme.colors.onSurfaceVariant;
  };

  const renderItem = ({ item }: { item: MatchResult }) => (
    <Card style={styles.card} mode="elevated">
      <Card.Content>
        <View style={styles.cardHeader}>
          <Text variant="titleMedium" style={styles.companyName} numberOfLines={1}>
            {item.company_name}
          </Text>
          <Chip
            compact
            style={[styles.scoreChip, { borderColor: scoreColor(item.match_score) }]}
            textStyle={{ color: scoreColor(item.match_score), fontWeight: '700' }}
          >
            {Math.round(item.match_score * 100)}% match
          </Chip>
        </View>
      </Card.Content>
      <Card.Actions>
        <Button
          mode="contained"
          onPress={() => handleConnect(item)}
          loading={connectingId === item.user_id}
          disabled={connectingId !== null}
          compact
        >
          {connectLabel(item.user_id)}
        </Button>
      </Card.Actions>
    </Card>
  );

  if (loading) {
    return (
      <View style={styles.centered}>
        <ActivityIndicator size="large" />
        <Text
          variant="bodyMedium"
          style={[styles.loadingText, { color: theme.colors.onSurfaceVariant }]}
        >
          Finding your matches…
        </Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {loadError && (
        <Banner
          visible
          icon="alert-circle-outline"
          actions={[{ label: 'Retry', onPress: loadMatches }]}
        >
          Could not load matches. Check that the server is running.
        </Banner>
      )}
      <FlatList
        data={matches}
        keyExtractor={(item) => item.user_id}
        renderItem={renderItem}
        contentContainerStyle={styles.list}
        ListHeaderComponent={
          !loadError ? (
            <View style={styles.listHeader}>
              <Text variant="headlineSmall" style={styles.headerTitle}>
                Your Matches
              </Text>
              <Text
                variant="bodyMedium"
                style={{ color: theme.colors.onSurfaceVariant }}
              >
                {matches.length} potential partner{matches.length !== 1 ? 's' : ''} found
              </Text>
            </View>
          ) : null
        }
        ListEmptyComponent={
          !loadError ? (
            <View style={styles.centered}>
              <Text
                variant="bodyLarge"
                style={{ color: theme.colors.onSurfaceVariant }}
              >
                No matches found yet.
              </Text>
            </View>
          ) : null
        }
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  centered: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    padding: 32,
    gap: 12,
  },
  loadingText: {
    marginTop: 12,
  },
  list: {
    padding: 16,
    paddingBottom: 32,
  },
  listHeader: {
    marginBottom: 16,
  },
  headerTitle: {
    fontWeight: '700',
    marginBottom: 4,
  },
  card: {
    marginBottom: 12,
    borderRadius: 12,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  companyName: {
    fontWeight: '600',
    flex: 1,
    marginRight: 8,
  },
  scoreChip: {
    borderWidth: 1,
    backgroundColor: 'transparent',
  },
});
