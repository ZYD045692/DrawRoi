// 定义模型类型 — 对应后端 /models 接口
export interface EditModel {
  id: number
  name: string
  description: string // 描述
  version: string // 版本号
  status: number // 0=下线, 1=在线
}
