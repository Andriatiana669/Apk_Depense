import axios, {
  AxiosError,
  AxiosInstance,
  AxiosRequestConfig,
  AxiosResponse,
  InternalAxiosRequestConfig,
} from "axios";

// Étendre le type pour ajouter des propriétés personnalisées
declare module 'axios' {
  interface InternalAxiosRequestConfig {
    _retry?: boolean;
  }
}

// Configuration de l'instance Axios
const api: AxiosInstance = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL + "api/", // Ex: http://localhost:8000/api/
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // Timeout de 10s pour éviter les hangs
});

// Intercepteur pour ajouter le token d'authentification
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem('access');
    if (token) {
      config.headers = config.headers || {}; // Assure que headers existe
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error: AxiosError) => {
    return Promise.reject(error);
  }
);

// Intercepteur de réponse pour gérer les erreurs globales (ex. 401 pour refresh token ou logout)
api.interceptors.response.use(
  (response: AxiosResponse) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean };
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true; // Évite les boucles infinies

      // Si pas de refresh, simple logout
      localStorage.removeItem('access');
      localStorage.removeItem('refresh');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Types pour les réponses API (adapté à DRF : souvent direct { data } sans wrapper extra)
export interface ApiResponse<T = any> {
  access?: string;
  refresh?: string;
  user?: { id: number; email: string; poste: string };
  data?: T;
  message?: string;
  errors?: string[];
}

// Fonctions utilitaires pour les appels API
const handleResponse = <T>(response: AxiosResponse<ApiResponse<T>>): T => {
  const result = response.data.data || response.data; // DRF retourne souvent direct
  if (response.data.errors) {
    throw new Error(response.data.errors.join(', '));
  }
  if (!result) {
    throw new Error('Réponse API vide');
  }
  return result as T;
};

const handleError = (error: AxiosError<ApiResponse>): never => {
  const message = error.response?.data?.message || error.response?.data?.errors?.[0] || error.message || 'Une erreur est survenue';
  throw new Error(message);
};

// Fonctions spécifiques aux endpoints (basées sur tes ViewSets et modèles)
export const authAPI = {
  // Login: POST /login/ (aligné sur backend : { access, refresh, user })
  login: async (credentials: { email: string; password: string }): Promise<{ access: string; refresh: string; user: { id: number; email: string; poste: string } }> => {
    const response = await api.post<ApiResponse<{ access: string; refresh: string; user: { id: number; email: string; poste: string } }>>('login/', credentials);
    const result = handleResponse(response);
    // Stocke automatiquement pour usage global
    localStorage.setItem('access', result.access);
    localStorage.setItem('refresh', result.refresh);
    localStorage.setItem('user', JSON.stringify(result.user));
    return result;
  },
  // Inscription: POST /users/ (utilise UserSerializer)
  register: async (userData: {
    username: string;
    first_name: string;
    last_name?: string;
    email: string;
    poste?: string;
    agence_id?: number;
    prestation_type_ids?: number[];
    password?: string;
  }): Promise<{ id: number; message: string }> => {
    const response = await api.post<ApiResponse<{ id: number }>>('users/', userData);
    const result = handleResponse(response); // result est de type { id: number }
    return { id: result.id, message: "Utilisateur enregistré avec succès" };
  },
  // Logout: Efface le token localement (pas d'endpoint backend nécessaire)
  logout: (): void => {
    localStorage.removeItem('access');
    localStorage.removeItem('refresh');
    localStorage.removeItem('user');
    window.location.href = '/login';
  },
};

export const usersAPI = {
  getUsers: async (params?: { agency?: number; poste?: string }): Promise<any[]> => {
    const response = await api.get<ApiResponse<any[]>>('users/', { params });
    return handleResponse(response);
  },
  getUser: async (id: number): Promise<any> => {
    const response = await api.get<ApiResponse<any>>(`users/${id}/`);
    return handleResponse(response);
  },
  updateUser: async (id: number, data: Partial<any>): Promise<any> => {
    const response = await api.put<ApiResponse<any>>(`users/${id}/`, data);
    return handleResponse(response);
  },
};

export const agenciesAPI = {
  getAgencies: async (): Promise<any[]> => {
    const response = await api.get<ApiResponse<any[]>>('agencies/');
    return handleResponse(response);
  },
  getAgency: async (id: number): Promise<any> => {
    const response = await api.get<ApiResponse<any>>(`agencies/${id}/`);
    return handleResponse(response);
  },
};

export const prestationTypesAPI = {
  getPrestationTypes: async (): Promise<any[]> => {
    const response = await api.get<ApiResponse<any[]>>('prestation-types/');
    return handleResponse(response);
  },
};

export const appelsOffresAPI = {
  getAppelsOffres: async (params?: { responsable_com?: number; statut?: string; agence?: number }): Promise<any[]> => {
    const response = await api.get<ApiResponse<any[]>>('appels-offres/', { params });
    return handleResponse(response);
  },
  getAppelOffre: async (id: number): Promise<any> => {
    const response = await api.get<ApiResponse<any>>(`appels-offres/${id}/`);
    return handleResponse(response);
  },
  createAppelOffre: async (data: {
    reference_id?: string;
    prestation_ids?: number[]; // Aligné sur serializer
    date_debut_prevue_ao?: string;
    // ... autres champs
  }): Promise<{ id: number }> => {
    const response = await api.post<ApiResponse<{ id: number }>>('appels-offres/', data);
    return handleResponse(response);
  },
  updateAppelOffre: async (id: number, data: Partial<any>): Promise<any> => {
    const response = await api.put<ApiResponse<any>>(`appels-offres/${id}/`, data);
    return handleResponse(response);
  },
};

// Exemple d'endpoint custom (de ta vue: GET /get_ca_users_agence/?agency_id=1)
export const customAPI = {
  getCAUsersByAgency: async (agencyId: number): Promise<any[]> => {
    const response = await api.get<ApiResponse<any[]>>('get_ca_users_agence/', { params: { agency_id: agencyId } });
    return handleResponse(response);
  },
};

// Export pour usage direct (ex. loginUser(credentials))
export const loginUser = authAPI.login;

// Export par défaut pour usage direct (ex. api.get('/custom/'))
export default api;