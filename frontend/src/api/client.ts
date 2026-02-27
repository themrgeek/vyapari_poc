import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

export const BASE_URL = 'http://localhost:8000';
export const USER_ID_KEY = '@vyapari_user_id';

export const api = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 15000,
});

// ── AsyncStorage helpers ───────────────────────────────────────────

export const storeUserId = (id: string) => AsyncStorage.setItem(USER_ID_KEY, id);
export const getStoredUserId = () => AsyncStorage.getItem(USER_ID_KEY);
export const clearUserId = () => AsyncStorage.removeItem(USER_ID_KEY);

// ── /api/users ─────────────────────────────────────────────────────

export type UserType = 'buyer' | 'supplier';

export interface RegisterRequest {
  email: string;
  company_name: string;
  user_type: UserType;
  description?: string;
}

export interface RegisterResponse {
  user_id: string;
  message: string;
}

export const registerUser = (payload: RegisterRequest) =>
  api.post<RegisterResponse>('/api/users/register', payload);

// ── /api/matches ───────────────────────────────────────────────────

export interface MatchResult {
  user_id: string;
  company_name: string;
  match_score: number;
}

export interface FindMatchesResponse {
  user_id: string;
  user_type: string;
  matches: MatchResult[];
}

export const findMatches = (userId: string) =>
  api.post<FindMatchesResponse>('/api/matches/find', { user_id: userId });

// ── /matches (CRUD — needed to create a storable match record) ─────

export interface MatchRecord {
  id: string;
  buyer_id: string;
  supplier_id: string;
  match_score: number;
  status: string;
  created_at: string;
}

export const createMatchRecord = (payload: {
  buyer_id: string;
  supplier_id: string;
  match_score: number;
}) => api.post<MatchRecord>('/matches/', payload);

// ── /api/emails ────────────────────────────────────────────────────

export interface GenerateEmailResponse {
  match_id: string;
  buyer_company: string;
  supplier_company: string;
  content: string;
  source: string;
}

export const generateEmail = (matchId: string) =>
  api.post<GenerateEmailResponse>('/api/emails/generate', { match_id: matchId });

export interface EmailDraftResponse {
  draft_id: string;
  match_id: string;
  content: string;
  approved: boolean;
  sent: boolean;
  message: string;
}

// ── /users (CRUD — for profile screen) ────────────────────────────

export interface UserResponse {
  id: string;
  email: string;
  company_name: string;
  user_type: UserType;
  description: string | null;
  created_at: string;
}

export const getUser = (userId: string) =>
  api.get<UserResponse>(`/users/${userId}`);

// ── /email-drafts (CRUD — for dashboard stats) ─────────────────────

export interface EmailDraftRecord {
  id: string;
  match_id: string;
  content: string;
  approved: boolean;
  sent: boolean;
  created_at: string;
}

export const listEmailDrafts = (params: {
  approved?: boolean;
  sent?: boolean;
  limit?: number;
}) => api.get<EmailDraftRecord[]>('/email-drafts/', { params });

export const saveEmailDraft = (matchId: string, content: string) =>
  api.post<EmailDraftResponse>('/api/emails/save', {
    match_id: matchId,
    content,
  });

export const approveEmail = (draftId: string) =>
  api.post<EmailDraftResponse>(`/api/emails/approve/${draftId}`);

export const sendEmail = (draftId: string) =>
  api.post<EmailDraftResponse>(`/api/emails/send/${draftId}`);

// ── Negotiation ───────────────────────────────────────────────────────────

export interface NegotiationMessageData {
  id: string;
  role: 'user' | 'ai';
  content: string;
  created_at: string;
}

export interface NegotiationHistoryResponse {
  deal_id: string;
  match_id: string;
  status: string;
  messages: NegotiationMessageData[];
}

export interface NegotiateRespondResponse {
  deal_id: string;
  ai_message: NegotiationMessageData;
  status: string;
}

export interface AcceptDealResponseData {
  deal_id: string;
  status: string;
  message: string;
}

export const startNegotiation = (matchId: string) =>
  api.post<NegotiationHistoryResponse>('/api/negotiate/start', { match_id: matchId });

export const sendNegotiationMessage = (dealId: string, message: string) =>
  api.post<NegotiateRespondResponse>('/api/negotiate/respond', { deal_id: dealId, message });

export const getNegotiationHistory = (dealId: string) =>
  api.get<NegotiationHistoryResponse>(`/api/negotiate/${dealId}/history`);

export const acceptDeal = (dealId: string) =>
  api.post<AcceptDealResponseData>('/api/negotiate/accept', { deal_id: dealId });

// ── Analytics ─────────────────────────────────────────────────────────────

export interface StatsResponse {
  total_users: number;
  total_matches: number;
  avg_match_score: number;
  success_rate: number;
}

export const getStats = () => api.get<StatsResponse>('/api/analytics/stats');
