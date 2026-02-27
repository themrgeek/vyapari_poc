import React, { useState } from 'react';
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
import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { approveEmail, saveEmailDraft, sendEmail } from '../api/client';
import { RootStackParamList } from '../navigation/types';

type Props = NativeStackScreenProps<RootStackParamList, 'EmailApproval'>;

type Step = 'idle' | 'saving' | 'approving' | 'sending' | 'done';

const stepLabel: Record<Step, string> = {
  idle: 'Approve & Send',
  saving: 'Saving draft…',
  approving: 'Approving…',
  sending: 'Sending…',
  done: 'Sent!',
};

export default function EmailApprovalScreen({ route, navigation }: Props) {
  const { matchId, content, buyerCompany, supplierCompany, source } = route.params;
  const theme = useTheme();

  const [step, setStep] = useState<Step>('idle');
  const busy = step !== 'idle' && step !== 'done';

  const handleApproveAndSend = async () => {
    setStep('saving');
    try {
      const { data: draft } = await saveEmailDraft(matchId, content);

      setStep('approving');
      await approveEmail(draft.draft_id);

      setStep('sending');
      const { data: sent } = await sendEmail(draft.draft_id);

      setStep('done');
      Alert.alert(
        'Email Sent',
        sent.message,
        [{ text: 'Back to Matches', onPress: () => navigation.goBack() }],
        { cancelable: false },
      );
    } catch (err: any) {
      setStep('idle');
      const detail = err?.response?.data?.detail;
      Alert.alert(
        'Failed to Send',
        detail ?? 'Something went wrong. Please try again.',
      );
    }
  };

  const handleEdit = () => {
    Alert.alert('Edit Email', 'Email editing will be available in the next update.');
  };

  return (
    <ScrollView
      contentContainerStyle={styles.container}
      keyboardShouldPersistTaps="handled"
    >
      {/* Header */}
      <View style={styles.header}>
        <Surface
          style={[
            styles.iconBadge,
            { backgroundColor: theme.colors.primaryContainer },
          ]}
        >
          <Icon source="email-fast-outline" size={24} color={theme.colors.primary} />
        </Surface>
        <View style={styles.headerText}>
          <Text variant="labelSmall" style={{ color: theme.colors.onSurfaceVariant }}>
            FROM → TO
          </Text>
          <Text variant="titleMedium" style={styles.companiesLabel} numberOfLines={1}>
            {buyerCompany} → {supplierCompany}
          </Text>
        </View>
      </View>

      {/* AI badge */}
      {source === 'openai' && (
        <Chip
          icon="creation"
          compact
          style={[styles.aiBadge, { backgroundColor: theme.colors.secondaryContainer }]}
          textStyle={{ color: theme.colors.secondary }}
        >
          AI-generated
        </Chip>
      )}

      {/* Email content card */}
      <Card style={styles.emailCard} mode="outlined">
        <Card.Content>
          <Text
            variant="labelMedium"
            style={[styles.emailLabel, { color: theme.colors.onSurfaceVariant }]}
          >
            EMAIL CONTENT
          </Text>
          <Divider style={styles.divider} />
          <Text variant="bodyMedium" style={styles.emailContent}>
            {content}
          </Text>
        </Card.Content>
      </Card>

      {/* Actions */}
      <View style={styles.actions}>
        {busy && (
          <View style={styles.progressRow}>
            <ActivityIndicator size="small" color={theme.colors.primary} />
            <Text
              variant="bodySmall"
              style={[styles.progressLabel, { color: theme.colors.onSurfaceVariant }]}
            >
              {stepLabel[step]}
            </Text>
          </View>
        )}

        <Button
          mode="contained"
          onPress={handleApproveAndSend}
          loading={busy}
          disabled={busy || step === 'done'}
          icon="send"
          style={styles.primaryButton}
          contentStyle={styles.buttonContent}
        >
          {stepLabel[step]}
        </Button>

        <Button
          mode="outlined"
          onPress={handleEdit}
          disabled={busy || step === 'done'}
          icon="pencil-outline"
          style={styles.secondaryButton}
          contentStyle={styles.buttonContent}
        >
          Edit
        </Button>

        <Button
          mode="text"
          onPress={() => navigation.goBack()}
          disabled={busy}
          icon="arrow-left"
        >
          Back to Matches
        </Button>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    padding: 20,
    paddingTop: 28,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 14,
  },
  iconBadge: {
    width: 50,
    height: 50,
    borderRadius: 25,
    alignItems: 'center',
    justifyContent: 'center',
    elevation: 0,
  },
  headerText: {
    marginLeft: 12,
    flex: 1,
  },
  companiesLabel: {
    fontWeight: '600',
  },
  aiBadge: {
    alignSelf: 'flex-start',
    marginBottom: 14,
  },
  emailCard: {
    borderRadius: 12,
    marginBottom: 28,
  },
  emailLabel: {
    letterSpacing: 0.8,
    marginBottom: 8,
  },
  divider: {
    marginBottom: 14,
  },
  emailContent: {
    lineHeight: 22,
  },
  actions: {
    gap: 10,
  },
  progressRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 4,
  },
  progressLabel: {
    fontStyle: 'italic',
  },
  primaryButton: {
    borderRadius: 8,
  },
  secondaryButton: {
    borderRadius: 8,
  },
  buttonContent: {
    paddingVertical: 6,
  },
});
