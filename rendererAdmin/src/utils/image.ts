import { BASE_URL } from './request'

/**
 * 将后端返回的图片路径转换为完整 URL
 */
export function toImageUrl(path: string | undefined): string | undefined {
  if (!path) return undefined
  if (path.startsWith('http://') || path.startsWith('https://')) {
    return path
  }
  if (path.startsWith('/')) {
    return BASE_URL + path
  }
  return BASE_URL + '/' + path
}
