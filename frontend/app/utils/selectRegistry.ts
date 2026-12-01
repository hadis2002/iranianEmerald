let activeCloser: (() => void) | null = null

export function registerSelectCloser(close: () => void) {
  if (activeCloser && activeCloser !== close) activeCloser()
  activeCloser = close
}

export function unregisterSelectCloser(close: () => void) {
  if (activeCloser === close) activeCloser = null
}
