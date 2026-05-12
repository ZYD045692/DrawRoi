import { DataLine, User, List, Flag, Cpu, UserFilled } from '@element-plus/icons-vue'
import type { Component } from 'vue'

export interface MenuItem {
  path: string
  title: string
  icon: Component
  matchPrefix?: string
}

export const SITE_NAME = 'DrawROI'

export const menuItems: MenuItem[] = [
  { path: '/', title: '仪表盘', icon: DataLine },
  { path: '/users', title: '用户管理', icon: User },
  { path: '/tasks', title: '任务管理', icon: List, matchPrefix: '/task/' },
  { path: '/marks', title: '标记管理', icon: Flag },
  { path: '/models', title: '模型管理', icon: Cpu },
  { path: '/admins', title: '管理员管理', icon: UserFilled },
]

const titleMap: Record<string, string> = {
  '/login': '登录',
  '/task': '任务详情',
  '/review': '对比审查',
}
for (const item of menuItems) {
  titleMap[item.path] = item.title
}

export function getPageTitle(path: string): string {
  if (titleMap[path]) return `${SITE_NAME} - ${titleMap[path]}`
  for (const [key, title] of Object.entries(titleMap)) {
    if (path.startsWith(key + '/') || path === key) {
      return `${SITE_NAME} - ${title}`
    }
  }
  return SITE_NAME
}
