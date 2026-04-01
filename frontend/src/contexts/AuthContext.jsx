import React, { createContext, useContext, useState, useEffect } from 'react';
import { onAuthStateChanged, signInWithEmailAndPassword, createUserWithEmailAndPassword, signOut } from 'firebase/auth';
import { auth } from '../firebase';
import { authService } from '../services/apiService';

const AuthContext = createContext();

export const useAuth = () => useContext(AuthContext);

export const AuthProvider = ({ children }) => {
  const [currentUser, setCurrentUser] = useState(null);
  const [userProfile, setUserProfile] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, async (user) => {
      if (user) {
        setCurrentUser(user);
        try {
          // Send token to backend to sync and get profile
          const token = await user.getIdToken();
          const res = await authService.login(token);
          if (res.data.profile) {
            setUserProfile(res.data.profile);
          }
        } catch (error) {
          console.error("Error fetching user profile:", error);
          // If login fails, try to fetch profile directly
          try {
             const profileRes = await authService.getProfile(user.uid);
             setUserProfile(profileRes.data);
          } catch(e) {
             console.log("Profile not found yet", e);
          }
        }
      } else {
        setCurrentUser(null);
        setUserProfile(null);
      }
      setLoading(false);
    });

    return unsubscribe;
  }, []);

  const login = (email, password) => {
    return signInWithEmailAndPassword(auth, email, password);
  };

  const register = async (email, password, additionalData) => {
    // We handle the creation purely through backend to avoid race conditions,
    // or create here and then call backend registration. Let's call backend directly
    // which handles Firebase Auth creation
    return authService.register({
      email,
      password,
      ...additionalData
    });
  };

  const logout = () => {
    return signOut(auth);
  };

  const value = {
    currentUser,
    userProfile,
    login,
    register,
    logout,
    loading
  };

  return (
    <AuthContext.Provider value={value}>
      {!loading && children}
    </AuthContext.Provider>
  );
};
