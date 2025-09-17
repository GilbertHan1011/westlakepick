// Utility function to resolve asset paths for deployment
export const getAssetPath = (path) => {
  const base = import.meta.env.BASE_URL || '/';

  // In development, BASE_URL is '/', so paths work as-is
  if (base === '/') {
    return path;
  }

  // If path already includes the base, don't double-add it
  if (path.startsWith(base)) {
    return path;
  }

  // Remove leading slash and combine with base
  const cleanPath = path.startsWith('/') ? path.slice(1) : path;
  return base + cleanPath;
};

// Convenience function specifically for images
export const getImagePath = (imagePath) => {
  return getAssetPath(imagePath);
};