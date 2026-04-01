import axios from 'axios';
import { auth } from '../firebase';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Request interceptor to add auth token
api.interceptors.request.use(async (config) => {
  if (auth.currentUser) {
    const token = await auth.currentUser.getIdToken();
    config.headers.Authorization = `Bearer ${token}`;
    config.headers['X-User-UID'] = auth.currentUser.uid;
  }
  return config;
}, (error) => {
  return Promise.reject(error);
});

export const authService = {
  register: (data) => api.post('/register', data),
  login: (idToken) => api.post('/login', { id_token: idToken }),
  getProfile: (uid) => api.get(`/profile/${uid}`),
};

export const foodService = {
  addFood: (data) => api.post('/add_food', data),
  getAllFood: (params) => api.get('/food_list', { params }),
  getFoodById: (id) => api.get(`/food/${id}`),
  getMyListings: () => api.get('/my_listings'),
  updateFood: (id, data) => api.put(`/food/${id}`, data),
  deleteFood: (id) => api.delete(`/food/${id}`),
};

export const bookingService = {
  requestFood: (data) => api.post('/request_food', data),
  acceptRequest: (data) => api.post('/accept_request', data),
  completeBooking: (data) => api.post('/complete_booking', data),
  getMyBookings: (role) => api.get('/bookings', { params: { role } }),
  getFoodRequests: (foodId) => api.get(`/food_requests/${foodId}`),
};

export const dashboardService = {
  getStats: (role) => api.get('/dashboard', { params: { role } }),
  getNotifications: () => api.get('/notifications'),
  markNotificationRead: (id) => api.put(`/notifications/${id}/read`),
};

export default api;
