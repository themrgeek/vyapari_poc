import type { NavigatorScreenParams } from '@react-navigation/native';

// ── Tab navigator ──────────────────────────────────────────────────
export type TabParamList = {
  Dashboard: undefined;
  Matches: undefined;
  Profile: undefined;
};

// ── Root stack ─────────────────────────────────────────────────────
// EmailApproval and Negotiation sit above the tab bar (full-screen).
export type RootStackParamList = {
  Register: undefined;
  Main: NavigatorScreenParams<TabParamList>;
  Matches: {
    userId: string;
    userType: 'buyer' | 'supplier';
  };
  Dashboard: undefined;
  EmailApproval: {
    matchId: string;
    content: string;
    buyerCompany: string;
    supplierCompany: string;
    source: string;
  };
  Negotiation: {
    matchId: string;
    companyName: string;
  };
};
