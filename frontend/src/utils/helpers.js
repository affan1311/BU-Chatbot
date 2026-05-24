import { marked } from "marked";

// Format timestamp to readable format
export const formatTime = (timestamp) => {
  try {
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return "just now";
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;

    return date.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return "";
  }
};

// Format markdown content
export const formatMarkdown = (content) => {
  try {
    return marked.parse(content, {
      breaks: true,
      gfm: true,
    });
  } catch {
    return content;
  }
};

// Truncate text
export const truncateText = (text, maxLength = 50) => {
  if (text.length > maxLength) {
    return text.substring(0, maxLength) + "...";
  }
  return text;
};

// Copy text to clipboard
export const copyToClipboard = async (text) => {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    return false;
  }
};

// Generate a unique ID
export const generateId = () => {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
};

// Suggested prompts for students
export const suggestedPrompts = [
  "What is Bahria University admission criteria?",
  "Tell me about BS Computer Science program",
  "What is the fee structure for engineering?",
  "Hostel facilities and accommodation options?",
  "What are the scholarship opportunities?",
  "Campus location and transportation?",
  "Exam policies and grading system?",
  "Tell me about Bahria University events",
];
