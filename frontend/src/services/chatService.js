import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

const normalizeApiError = (error, fallback) => {
  const data = error.response?.data;
  if (typeof data === "string") return { error: data };
  if (data?.error) return data;
  if (data?.detail) return { error: data.detail };
  if (error.message) return { error: error.message };
  return { error: fallback };
};

export const chatService = {
  // Send a message to the chatbot
  sendMessage: async (message, sessionId = null) => {
    try {
      const response = await api.post("/chat", {
        message,
        session_id: sessionId,
      });
      return response.data;
    } catch (error) {
      throw normalizeApiError(error, "Failed to send message");
    }
  },

  // Get all chat sessions
  getChatHistory: async () => {
    try {
      const response = await api.get("/chats");
      return response.data;
    } catch (error) {
      throw normalizeApiError(error, "Failed to fetch chat history");
    }
  },

  // Get a specific chat session
  getChat: async (sessionId) => {
    try {
      const response = await api.get(`/chats/${sessionId}`);
      return response.data;
    } catch (error) {
      throw normalizeApiError(error, "Failed to fetch chat");
    }
  },

  // Delete a chat session
  deleteChat: async (sessionId) => {
    try {
      const response = await api.delete(`/chats/${sessionId}`);
      return response.data;
    } catch (error) {
      throw normalizeApiError(error, "Failed to delete chat");
    }
  },

  // Create a new chat
  newChat: async () => {
    try {
      const response = await api.post("/new-chat");
      return response.data;
    } catch (error) {
      throw normalizeApiError(error, "Failed to create new chat");
    }
  },
};
