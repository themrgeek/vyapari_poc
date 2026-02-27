import React, { createContext, useContext, useState } from 'react';
import { UserType } from '../api/client';

export interface UserProfile {
  userId: string;
  userType: UserType;
  companyName: string;
  email: string;
  description?: string | null;
}

interface UserContextValue {
  user: UserProfile | null;
  setUser: (profile: UserProfile | null) => void;
}

const UserContext = createContext<UserContextValue>({
  user: null,
  setUser: () => {},
});

export function UserProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserProfile | null>(null);
  return (
    <UserContext.Provider value={{ user, setUser }}>
      {children}
    </UserContext.Provider>
  );
}

export const useUser = () => useContext(UserContext);
