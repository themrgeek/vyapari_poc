import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  Alert,
  FlatList,
  KeyboardAvoidingView,
  Platform,
  StyleSheet,
  View,
} from 'react-native';
import {
  ActivityIndicator,
  Button,
  Chip,
  Divider,
  IconButton,
  Surface,
  Text,
  TextInput,
  useTheme,
} from 'react-native-paper';
import { NativeStackScreenProps } from '@react-navigation/native-stack';
import {
  acceptDeal,
  NegotiationMessageData,
  sendNegotiationMessage,
  startNegotiation,
} from '../api/client';
import { RootStackParamList } from '../navigation/types';

type Props = NativeStackScreenProps<RootStackParamList, 'Negotiation'>;

const QUICK_TOPICS = [
  'What pricing can you offer?',
  'What are the delivery timelines?',
  'What is your minimum order quantity?',
  'Do you have quality certifications?',
  'What payment terms do you offer?',
];

export default function NegotiationScreen({ route, navigation }: Props) {
  const { matchId, companyName } = route.params;
  const theme = useTheme();
  const listRef = useRef<FlatList>(null);

  const [dealId, setDealId] = useState<string | null>(null);
  const [messages, setMessages] = useState<NegotiationMessageData[]>([]);
  const [status, setStatus] = useState('negotiating');
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [accepting, setAccepting] = useState(false);

  const isActive = status === 'negotiating';

  const initNegotiation = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await startNegotiation(matchId);
      setDealId(data.deal_id);
      setMessages(data.messages);
      setStatus(data.status);
    } catch {
      Alert.alert('Error', 'Failed to start negotiation.');
      navigation.goBack();
    } finally {
      setLoading(false);
    }
  }, [matchId, navigation]);

  useEffect(() => {
    initNegotiation();
  }, [initNegotiation]);

  const handleSend = async (text?: string) => {
    const msg = (text ?? input).trim();
    if (!msg || !dealId) return;

    const optimistic: NegotiationMessageData = {
      id: `temp-${Date.now()}`,
      role: 'user',
      content: msg,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, optimistic]);
    setInput('');
    setSending(true);

    try {
      const { data } = await sendNegotiationMessage(dealId, msg);
      setMessages((prev) => [...prev.filter((m) => m.id !== optimistic.id), optimistic, data.ai_message]);
      setStatus(data.status);
    } catch {
      setMessages((prev) => prev.filter((m) => m.id !== optimistic.id));
      Alert.alert('Error', 'Failed to send message.');
    } finally {
      setSending(false);
    }
  };

  const handleAccept = async () => {
    if (!dealId) return;
    setAccepting(true);
    try {
      const { data } = await acceptDeal(dealId);
      setStatus(data.status);
      Alert.alert('Deal Accepted!', data.message, [
        { text: 'OK', onPress: () => navigation.goBack() },
      ]);
    } catch {
      Alert.alert('Error', 'Failed to accept deal.');
    } finally {
      setAccepting(false);
    }
  };

  const statusColor =
    status === 'accepted'
      ? '#10B981'
      : status === 'rejected'
        ? '#EF4444'
        : theme.colors.primary;

  const renderMessage = ({ item }: { item: NegotiationMessageData }) => {
    const isUser = item.role === 'user';
    return (
      <View style={[styles.bubble, isUser ? styles.userBubble : styles.aiBubble]}>
        <Surface
          style={[
            styles.bubbleSurface,
            {
              backgroundColor: isUser
                ? theme.colors.primary
                : theme.colors.surfaceVariant,
            },
          ]}
          elevation={0}
        >
          <Text
            variant="bodyMedium"
            style={{ color: isUser ? '#FFFFFF' : theme.colors.onSurface, lineHeight: 22 }}
          >
            {item.content}
          </Text>
        </Surface>
        <Text
          variant="labelSmall"
          style={[
            styles.timestamp,
            { color: theme.colors.onSurfaceVariant, textAlign: isUser ? 'right' : 'left' },
          ]}
        >
          {isUser ? 'You' : 'AI Negotiator'}
        </Text>
      </View>
    );
  };

  if (loading) {
    return (
      <View style={styles.centered}>
        <ActivityIndicator size="large" />
        <Text variant="bodyMedium" style={{ marginTop: 12 }}>
          Starting negotiation...
        </Text>
      </View>
    );
  }

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      keyboardVerticalOffset={Platform.OS === 'ios' ? 90 : 0}
    >
      {/* Header */}
      <Surface style={styles.header} elevation={1}>
        <View style={styles.headerRow}>
          <View style={{ flex: 1 }}>
            <Text variant="titleMedium" style={styles.headerTitle}>
              {companyName}
            </Text>
            <Chip
              compact
              style={[styles.statusChip, { borderColor: statusColor }]}
              textStyle={{ color: statusColor, fontSize: 11 }}
            >
              {status.toUpperCase()}
            </Chip>
          </View>
          {isActive && (
            <Button
              mode="contained"
              onPress={handleAccept}
              loading={accepting}
              disabled={accepting || sending}
              compact
              buttonColor="#10B981"
              icon="handshake"
            >
              Accept Deal
            </Button>
          )}
        </View>
      </Surface>

      {/* Messages */}
      <FlatList
        ref={listRef}
        data={messages}
        keyExtractor={(item) => item.id}
        renderItem={renderMessage}
        contentContainerStyle={styles.messageList}
        onContentSizeChange={() => listRef.current?.scrollToEnd({ animated: true })}
        onLayout={() => listRef.current?.scrollToEnd({ animated: false })}
      />

      {/* Quick topics (shown when few messages) */}
      {isActive && messages.length <= 2 && (
        <View style={styles.quickTopics}>
          <Text variant="labelMedium" style={{ color: theme.colors.onSurfaceVariant, marginBottom: 8 }}>
            Quick topics:
          </Text>
          <View style={styles.topicRow}>
            {QUICK_TOPICS.map((topic) => (
              <Chip
                key={topic}
                compact
                onPress={() => handleSend(topic)}
                style={styles.topicChip}
                textStyle={{ fontSize: 12 }}
                disabled={sending}
              >
                {topic.replace('What ', '').replace('?', '').replace('Do you have ', '')}
              </Chip>
            ))}
          </View>
        </View>
      )}

      <Divider />

      {/* Input area */}
      {isActive ? (
        <View style={styles.inputRow}>
          <TextInput
            value={input}
            onChangeText={setInput}
            placeholder="Type your message..."
            mode="outlined"
            dense
            style={styles.textInput}
            onSubmitEditing={() => handleSend()}
            disabled={sending}
            right={
              sending ? (
                <TextInput.Icon icon="loading" />
              ) : undefined
            }
          />
          <IconButton
            icon="send"
            mode="contained"
            onPress={() => handleSend()}
            disabled={!input.trim() || sending}
            iconColor="#FFFFFF"
            containerColor={theme.colors.primary}
            style={styles.sendButton}
          />
        </View>
      ) : (
        <Surface style={styles.closedBanner} elevation={0}>
          <Text
            variant="bodyMedium"
            style={{ color: statusColor, fontWeight: '600', textAlign: 'center' }}
          >
            This negotiation has been {status}.
          </Text>
          <Button
            mode="text"
            onPress={() => navigation.goBack()}
            style={{ marginTop: 4 }}
          >
            Back to Matches
          </Button>
        </Surface>
      )}
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FAFAFA',
  },
  centered: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  header: {
    padding: 14,
    paddingTop: 8,
    paddingBottom: 10,
    backgroundColor: '#FFFFFF',
  },
  headerRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  headerTitle: {
    fontWeight: '700',
    marginBottom: 4,
  },
  statusChip: {
    alignSelf: 'flex-start',
    borderWidth: 1,
    backgroundColor: 'transparent',
    height: 26,
  },
  messageList: {
    padding: 16,
    paddingBottom: 8,
  },
  bubble: {
    marginBottom: 12,
    maxWidth: '82%',
  },
  userBubble: {
    alignSelf: 'flex-end',
  },
  aiBubble: {
    alignSelf: 'flex-start',
  },
  bubbleSurface: {
    padding: 12,
    borderRadius: 16,
  },
  timestamp: {
    marginTop: 3,
    paddingHorizontal: 4,
  },
  quickTopics: {
    paddingHorizontal: 16,
    paddingBottom: 10,
  },
  topicRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 6,
  },
  topicChip: {
    marginBottom: 2,
  },
  inputRow: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 10,
    paddingBottom: Platform.OS === 'ios' ? 24 : 10,
    backgroundColor: '#FFFFFF',
  },
  textInput: {
    flex: 1,
    marginRight: 8,
    backgroundColor: '#FFFFFF',
    maxHeight: 100,
  },
  sendButton: {
    borderRadius: 24,
  },
  closedBanner: {
    padding: 20,
    backgroundColor: '#FFFFFF',
  },
});
