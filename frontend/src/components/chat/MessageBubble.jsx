import React, { useState } from "react";
import { motion } from "framer-motion";
import { FiCopy, FiCheck } from "react-icons/fi";
import {
  formatMarkdown,
  copyToClipboard,
  formatTime,
} from "../../utils/helpers";
import clsx from "clsx";

export const MessageBubble = ({ message, isLoading }) => {
  const [copied, setCopied] = useState(false);
  const isUser = message.role === "user";

  const handleCopy = async () => {
    const success = await copyToClipboard(message.content);
    if (success) {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      transition={{ duration: 0.3 }}
      className={clsx("flex gap-3 mb-4 animate-fade-in", {
        "justify-end": isUser,
        "justify-start": !isUser,
      })}
    >
      {/* Avatar */}
      {!isUser && (
        <div className="flex-shrink-0">
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-accent-cyan to-accent-blue flex items-center justify-center">
            <span className="text-xs font-bold text-white">AI</span>
          </div>
        </div>
      )}

      {/* Message Bubble */}
      <div
        className={clsx("max-w-xs lg:max-w-md xl:max-w-lg", {
          "max-w-xs": true,
        })}
      >
        <div
          className={clsx("relative px-4 py-3 rounded-2xl backdrop-blur-md", {
            "bg-gradient-to-r from-accent-cyan/20 to-accent-blue/20 border border-accent-cyan/30 text-white":
              !isUser,
            "bg-gradient-to-r from-accent-blue/40 to-accent-blue/30 border border-accent-blue/40 text-white":
              isUser,
          })}
        >
          {isLoading ? (
            <div className="flex space-x-2">
              <motion.div
                className="w-2 h-2 bg-accent-cyan rounded-full"
                animate={{ scale: [1, 1.2, 1] }}
                transition={{ duration: 0.6, repeat: Infinity }}
              />
              <motion.div
                className="w-2 h-2 bg-accent-cyan rounded-full"
                animate={{ scale: [1, 1.2, 1] }}
                transition={{ duration: 0.6, repeat: Infinity, delay: 0.1 }}
              />
              <motion.div
                className="w-2 h-2 bg-accent-cyan rounded-full"
                animate={{ scale: [1, 1.2, 1] }}
                transition={{ duration: 0.6, repeat: Infinity, delay: 0.2 }}
              />
            </div>
          ) : (
            <>
              <div
                className="prose prose-invert prose-sm max-w-none"
                dangerouslySetInnerHTML={{
                  __html: formatMarkdown(message.content),
                }}
              />
              {/* Timestamp */}
              <div className="text-xs text-gray-400 mt-2 opacity-70">
                {formatTime(message.timestamp)}
              </div>
            </>
          )}
        </div>

        {/* Copy Button for AI Messages */}
        {!isUser && !isLoading && (
          <motion.button
            onClick={handleCopy}
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            className="mt-2 flex items-center gap-1 text-xs text-gray-400 hover:text-accent-cyan transition-colors"
          >
            {copied ? (
              <>
                <FiCheck size={14} />
                <span>Copied!</span>
              </>
            ) : (
              <>
                <FiCopy size={14} />
                <span>Copy</span>
              </>
            )}
          </motion.button>
        )}
      </div>

      {/* User Avatar */}
      {isUser && (
        <div className="flex-shrink-0">
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-accent-blue to-accent-purple flex items-center justify-center">
            <span className="text-xs font-bold text-white">You</span>
          </div>
        </div>
      )}
    </motion.div>
  );
};
