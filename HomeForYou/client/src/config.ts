export const config = {
  server: {
    baseUrl: import.meta.env.VITE_API_URL ?? "http://localhost:8000",
  },
  storage: {
    user: import.meta.env.VITE_LOCAL_STORAGE_USER ?? "homeforyou_token",
  },
};
