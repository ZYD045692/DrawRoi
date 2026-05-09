type Level = 'debug' | 'info' | 'warn' | 'error'

const TAG = '[DrawROI]'

const STYLES: Record<Level, string> = {
  debug: 'color: #888',
  info:  'color: #409eff; font-weight: bold',
  warn:  'color: #e6a23c; font-weight: bold',
  error: 'color: #f56c6c; font-weight: bold',
}

function ts(): string {
  return new Date().toLocaleTimeString('zh-CN', { hour12: false })
}

function log(level: Level, module: string, message: string, ...args: unknown[]) {
  console[level](`%c${TAG} [${ts()}] [${module}] ${message}`, STYLES[level], ...args)
}

function error(module: string, message: string, err?: unknown) {
  console.error(`%c${TAG} [${ts()}] [${module}] ${message}`, STYLES.error)
  if (err instanceof Error) {
    console.error(`%c${TAG} [${ts()}] Stack:`, 'color: #f56c6c', err)
  } else if (err !== undefined) {
    console.error(`%c${TAG} [${ts()}] Cause:`, 'color: #f56c6c', err)
  }
}

export function useConsole() {
  return {
    info:  (mod: string, m: string, ...args: unknown[]) => log('info', mod, m, ...args),
    warn:  (mod: string, m: string, ...args: unknown[]) => log('warn', mod, m, ...args),
    error: (mod: string, m: string, err?: unknown) => error(mod, m, err),
    success: (mod: string, m: string, ...args: unknown[]) => {
      console.info(`%c${TAG} [${ts()}] [${mod}] ${m}`, 'color: #67c23a; font-weight: bold', ...args)
    },
  }
}

export const consoleLogger = {
  info:  (mod: string, m: string, ...args: unknown[]) => log('info', mod, m, ...args),
  warn:  (mod: string, m: string, ...args: unknown[]) => log('warn', mod, m, ...args),
  error: (mod: string, m: string, err?: unknown) => error(mod, m, err),
  success: (mod: string, m: string, ...args: unknown[]) => {
    console.info(`%c${TAG} [${ts()}] [${mod}] ${m}`, 'color: #67c23a; font-weight: bold', ...args)
  },
}
