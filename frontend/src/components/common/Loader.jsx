import React from "react";
import { motion } from "framer-motion";

export const Loader = () => {
  return (
    <div className="flex items-center justify-center space-x-2">
      <motion.div
        className="w-2 h-2 bg-accent-cyan rounded-full"
        animate={{ y: [0, -8, 0] }}
        transition={{ duration: 0.6, repeat: Infinity }}
      />
      <motion.div
        className="w-2 h-2 bg-accent-cyan rounded-full"
        animate={{ y: [0, -8, 0] }}
        transition={{ duration: 0.6, repeat: Infinity, delay: 0.1 }}
      />
      <motion.div
        className="w-2 h-2 bg-accent-cyan rounded-full"
        animate={{ y: [0, -8, 0] }}
        transition={{ duration: 0.6, repeat: Infinity, delay: 0.2 }}
      />
    </div>
  );
};

export const SkeletonLoader = ({ count = 3 }) => {
  return (
    <div className="space-y-4">
      {Array.from({ length: count }).map((_, i) => (
        <motion.div
          key={i}
          className="h-12 bg-dark-700 rounded-lg"
          animate={{ opacity: [0.5, 1, 0.5] }}
          transition={{ duration: 1.5, repeat: Infinity }}
        />
      ))}
    </div>
  );
};

export const Toast = ({ message, type = "info", onClose }) => {
  React.useEffect(() => {
    const timer = setTimeout(onClose, 3000);
    return () => clearTimeout(timer);
  }, [onClose]);

  const bgColor = {
    info: "bg-accent-blue",
    success: "bg-green-600",
    error: "bg-red-600",
    warning: "bg-yellow-600",
  }[type];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: 20 }}
      className={`${bgColor} text-white px-4 py-3 rounded-lg shadow-lg`}
    >
      {message}
    </motion.div>
  );
};
