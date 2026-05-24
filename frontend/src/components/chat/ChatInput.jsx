import React, { useState, useRef, useEffect } from "react";
import { motion } from "framer-motion";
import { FiSend } from "react-icons/fi";
import clsx from "clsx";

export const ChatInput = ({ onSendMessage, isLoading, disabled = false }) => {
  const [input, setInput] = useState("");
  const textareaRef = useRef(null);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height =
        Math.min(textareaRef.current.scrollHeight, 120) + "px";
    }
  }, [input]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !isLoading) {
      console.log("ChatInput: submitting message:", input);
      onSendMessage(input);
      setInput("");
      if (textareaRef.current) {
        textareaRef.current.style.height = "auto";
      }
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <motion.form
      onSubmit={handleSubmit}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: 0.2 }}
      className="px-4 pb-4"
    >
      <div
        className={clsx(
          "relative flex items-end gap-2 p-3 rounded-full",
          "bg-gradient-to-r from-dark-700 to-dark-800",
          "border border-gray-700/50",
          "backdrop-blur-md shadow-lg",
          "transition-all duration-300",
          "focus-within:border-accent-cyan/50 focus-within:shadow-lg focus-within:shadow-accent-cyan/20"
        )}
      >
        <textarea
          ref={textareaRef}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask me anything about Bahria University..."
          disabled={disabled || isLoading}
          rows={1}
          className={clsx(
            "flex-1 bg-transparent text-white placeholder-gray-500",
            "resize-none outline-none text-sm",
            "max-h-30 scrollbar-thin scrollbar-thumb-gray-700 scrollbar-track-transparent",
            "disabled:opacity-50"
          )}
        />

        <motion.button
          type="submit"
          disabled={disabled || isLoading || !input.trim()}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className={clsx(
            "flex-shrink-0 p-2 rounded-full",
            "bg-gradient-to-r from-accent-cyan to-accent-blue",
            "text-white transition-all duration-300",
            "disabled:opacity-50 disabled:cursor-not-allowed",
            "hover:shadow-lg hover:shadow-accent-cyan/30"
          )}
        >
          <FiSend size={18} />
        </motion.button>
      </div>

      <div className="mt-2 text-xs text-gray-500 text-center">
        Press{" "}
        <kbd className="px-2 py-1 bg-dark-700 rounded text-gray-400">Enter</kbd>{" "}
        to send,{" "}
        <kbd className="px-2 py-1 bg-dark-700 rounded text-gray-400">
          Shift+Enter
        </kbd>{" "}
        for new line
      </div>
    </motion.form>
  );
};
