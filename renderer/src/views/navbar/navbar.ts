import { reactive } from 'vue'

export const navbarItems = reactive([
  {
    ident: 'edit', // 编辑
    icon: 'tool',
  },
  {
    ident: 'batch-edit', // 批量编辑
    icon: 'edit2',
  },
  {
    ident: 'console', // 控制台
    icon: 'api',
  },
  {
    ident: 'task-history', // 任务历史
    icon: 'history',
  },
])
